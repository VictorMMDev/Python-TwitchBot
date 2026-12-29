import asyncio
import logging
import threading
import twitchio
from twitchio import eventsub
from twitchio.ext import commands
import queue

from dotenv import load_dotenv
import os

from database import initialisedb, loadtokens, inserttokens, updatetokens, loadpointsreward, chatorcommands ,randommedia, getsetting
from obs.obsmanager import OBSMANAGER
from ui.ui import ProgramUI



load_dotenv()

OWNER_ID = os.getenv("OWNER_ID")
CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
BOT_TOKEN = os.getenv("BOT_TOKEN")
BOT_REFRESH = os.getenv("BOT_REFRESH")
BOT_ID = os.getenv("BOT_ID")
BOT_USERNAME = os.getenv("BOT_USERNAME")
CHANNEL = os.getenv("CHANNEL")
CHANNEL_TOKEN = os.getenv("CHANNEL_TOKEN")
CHANNEL_REFRESH = os.getenv("CHANNEL_REFRESH")

if CLIENT_ID is None or CLIENT_SECRET is None or BOT_TOKEN is None or BOT_ID is None or BOT_USERNAME is None or CHANNEL is None or OWNER_ID is None or BOT_REFRESH is None or CHANNEL_TOKEN is None or CHANNEL_REFRESH is None:
    raise ValueError("Error in .env (MAIN).")

chatqueue = queue.Queue()
eventqueue = queue.Queue()
statusqueue = queue.Queue()
pausebot = threading.Event()


class Bot(commands.Bot):

    def __init__(self, chatqueue, eventqueue, statusqueue):  # We initialise the class.

        super().__init__(
            client_id=CLIENT_ID,
            client_secret=CLIENT_SECRET,
            bot_id=BOT_ID,
            owner_id=OWNER_ID,
            prefix="!"
        )

        self.obsmanager = OBSMANAGER(eventqueue)
        self.activeoperations = 0
        self.deactivatebot = False
        self.chatqueue = chatqueue
        self.eventqueue = eventqueue
        self.statusqueue = statusqueue
        self.viewertimecounter = 0
        self.twitchworking = False
        self.setupcomplete = False
        self.setupfailed = False


    async def setup_hook(self) -> None: # We execute this during the setup of the bot.
        await self.add_component(Commands())
        print("Setup complete")

        await self.subscribe_websocket(eventsub.ChatMessageSubscription(broadcaster_user_id=CHANNEL, user_id=BOT_ID))

        await self.subscribe_websocket(eventsub.ChannelPointsRedeemAddSubscription(broadcaster_user_id=CHANNEL, token_for=CHANNEL))

        await self.subscribe_websocket(payload=eventsub.ChannelFollowSubscription(broadcaster_user_id=CHANNEL, moderator_user_id=CHANNEL,), as_bot=False, token_for=CHANNEL)

        await self.subscribe_websocket(eventsub.ChannelCheerSubscription(broadcaster_user_id=CHANNEL, token_for=CHANNEL))

        await self.subscribe_websocket(eventsub.ChannelSubscribeSubscription(broadcaster_user_id=CHANNEL, token_for=CHANNEL))


    async def event_ready(self) -> None: # Indicator of successful setup.
        print(f"Logged in as: ", self.user)
        self.twitchworking = True
        self.setupcomplete = True


    async def event_message(self, message):

        if self.deactivatebot:
            return
        
        if message.chatter.id == self.bot_id: # Ignore messages from the bot.
            return

        self.activeoperations += 1
        try:
            chatmessage = f"{message.chatter.name}: {message.text}"
            self.chatqueue.put(chatmessage)
            print("CHAT:", message)
            
            if pausebot.is_set():
                self.activeoperations -= 1
                return

            chat = chatorcommands(message.text)

            if chat is not None:
                await message.broadcaster.send_message(chat[0],  sender = self.bot_id,  reply_to_message_id = message.id)
            else:
                await self.process_commands(message) # Activate commands (done automatically by TwitchIO but we are overriding it).
            self.activeoperations -= 1
        except Exception as e:
            print(f"Error on chat or command proccesing(main) {e}")
            self.activeoperations -= 1


    async def add_token(self, token: str, refresh: str) -> twitchio.authentication.ValidateTokenPayload:
        response = await super().add_token(token, refresh)
        print("ADD_TOKEN CALLED")

        if response.user_id == BOT_ID:
            self.activeoperations += 1
            try:
                updatetokens("bot", token, refresh)
            finally:
                self.activeoperations -= 1

        elif response.user_id == CHANNEL:
            self.activeoperations += 1
            try:
                updatetokens("streamer", token, refresh)
            finally:
                self.activeoperations -= 1

        return response


    async def event_custom_redemption_add(self, payload):


        if self.deactivatebot:
            return

        self.eventqueue.put(f"{payload.user.name} redeemed {payload.reward.title}")
        
        if pausebot.is_set():
            self.eventqueue.put("Bot paused, reward not shown.")
            return

        self.activeoperations += 1
        media = loadpointsreward(payload.reward.id) # media (image, sound, video, duration, x, y, width, height, name).

        print(payload.reward.id)

        if media is not None and media[8] == "randommedia":
            media = randommedia()

        if media is None: # Reward not found on DB.
            self.activeoperations -= 1
            return
    
        if media[0] is not None:
            await self.obsmanager.showimage(getsetting("scene", ""), media[0], media[3], media[4], media[5], media[6], media[7])

        if media[1] is not None:
            await self.obsmanager.playsoundorvideo(getsetting("scene", ""), media[1], media[3])

        if media[2] is not None:
            await self.obsmanager.playsoundorvideo(getsetting("scene", ""), media[2], media[3], media[4], media[5], media[6], media[7], True)
        
        print("Received.")
        print(payload)
        self.activeoperations -= 1


    async def event_follow(self, payload):
        print("NEW FOLLOW:", payload)
        self.eventqueue.put(f"{payload.user.name} followed")
        

    async def event_cheer(self, payload):
        print("CHEER:", payload)
        self.eventqueue.put(f"{payload.user.name} cheered {payload.bits} bits")


    async def event_subscription(self, payload):
        print("NEW SUB:", payload)
        self.eventqueue.put(f"{payload.user.name} subscribed(tier): {payload.tier}")


    async def statusloop(self):

        while not self.deactivatebot:

            obsworking = await self.obsmanager.isworking()
            if not obsworking and self.viewertimecounter % 5 == 0:
                await asyncio.to_thread(self.obsmanager.obs.connect)
            self.statusqueue.put(("obs", obsworking))

            self.statusqueue.put(("twitch", self.twitchworking))

            if self.viewertimecounter == 15:
                try:
                    streams = await self.fetch_streams(user_ids=[CHANNEL])
                    viewers = streams[0].viewer_count
                except Exception as e:
                    print(f"Error while getting viewer count (could be the stream is offline). {e}")
                    viewers = 0
                self.statusqueue.put(("viewers", viewers))
                self.viewertimecounter = 0
            else:
                self.viewertimecounter += 1

            await asyncio.sleep(1.5)




class Commands(commands.Component):

    @commands.command() # This is a decorator: it registers the method as a command.
    async def hi(self, ctx: commands.Context[Bot]) -> None:
        print("COMMAND FIRED")
        await ctx.reply(f"Hi {ctx.chatter}!")


    @commands.command()
    async def scene(self, ctx):
        print("scene")
        ctx.bot.obsmanager.setscene(getsetting("scene", "")) # The bot class is passed like a pointer in the context parameter.




if __name__ == "__main__":

    twitchio.utils.setup_logging(level=logging.INFO)

    stopprogram = threading.Event()

    initialisedb()

    bot_tokens = loadtokens("bot")
    channel_tokens = loadtokens("streamer")

    if bot_tokens is None:
        inserttokens("bot", BOT_TOKEN, BOT_REFRESH)
        bot_tokens = (BOT_TOKEN, BOT_REFRESH)

    if channel_tokens is None:
        inserttokens("streamer", CHANNEL_TOKEN, CHANNEL_REFRESH)
        channel_tokens = (CHANNEL_TOKEN, CHANNEL_REFRESH)


    async def runner() -> None:
        async with Bot(chatqueue, eventqueue, statusqueue) as bot:
            try:
                await bot.add_token(bot_tokens[0], bot_tokens[1]) # We input the tokens so TwitchIO can auto-refresh them.
                await bot.add_token(channel_tokens[0], channel_tokens[1])
                
                bottask = asyncio.create_task(bot.start(load_tokens=False))
                statustask = asyncio.create_task(bot.statusloop())
            except Exception as e:
                print(f"ERROR on bot start {e}.")
                bot.setupfailed = True
                stopprogram.set()

            while not stopprogram.is_set():
                await asyncio.sleep(0.5)

            while not bot.setupcomplete and not bot.setupfailed and not bottask.done(): # We wait for the setup to be done because if we close the bot in the middle of the setup (automatically done by TwitchIO) we are provoking exceptions.
                await asyncio.sleep(0.5)

            bot.deactivatebot = True

            while bot.activeoperations > 0:
                await asyncio.sleep(0.5)

            print("No active operations, shutting down.")
            statusqueue.put(("twitch", False))

            await bot.close()
            
            try:
                await bottask
                await statustask
            except Exception as e:
                print(f"Error in bot or status task: {e}")

    bot_thread = threading.Thread(
        target=asyncio.run,
        args=(runner(),)
    )

    bot_thread.start()

    app = ProgramUI(stopprogram, pausebot, chatqueue, eventqueue, statusqueue)

    try:
        app.run()

    except KeyboardInterrupt:
        print("Shutting down...")

    finally:
        stopprogram.set()
        bot_thread.join()
        print("Shutdown complete.")
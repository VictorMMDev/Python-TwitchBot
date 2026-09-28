```
!!! UPDATES PEOPLE UPDATES !!!
```
Ver 2.0 UI

WARNING this version has 1 recognised bug(On UIfeatures right below) and lacks planed comment support, theese will be added opn 2.1 (i go at a slower pace rn so i prefer to have 2.0 on github and later perfect the little things)

Fixed a bug that chatmessage output (a tuple) was inserted as a string.

Added Exception management to database.py and main.py

Created the UI code, with thread management and proper ui and ctrl c shutdown.

UI features:
        Viewer count.
        Obs and twitch connection status.
        Chat log.
        Events log.(Follows, Subs, Cheers, Channelpoints rewards)
        Database viewer/editor.(Add/Erase a row)
        (Chat and Events log gets restarted everytime dashboard gets loaded, this will be fixed on 2.1)
        Placeholders for a media folder viewing tool and settings.(most likely future updates)

Personal Notes:

I really thought ver 1.0 was good for a first feel but i knew it was too barebones.(sorry about the bug on chatmesage, would have fixed it earlier but main was half done by the time the bug was discovered)

After a lot of effort to learn python UI from nothing (althrough assisted) i have completed my promise of completing this "fast".(there were some relays from completion to github due to personal reasons)
I really had some motivation problems thus why this update took so much as i didnt really understand tkinter (i re-estudied the ui code when i only had an empty ugly dashboard),
but the implementation of the main code helped me continue the proyect.

I do intend to find new things to add, with an slower pace, as my initial idea of my twitch bot can be considered done and upgraded with this update and everything from now on are either 
interesting or funy things i might think of or encounter online.(basically idk what to do from now on as ver 2.0 is even better of my original idea of my twitch bot)


```
INFO !!!
```

This is a little project for gaining git, python and SQLite knowledge amongst other technologies, and to have a "simple" bot for my streams.


This project is published for people who want to:

```
-Host their own Twitch bot.

-Look through the source code.

-Use it as a starting point for a larger project.
```


If you don't have programming experience, there are many existing bots with a better UI that are considerably easier to configure and use.


This project mainly uses TwitchIO, obs-websocket, SQLite and tkinter.


This program is capable of:

```
-Reading chat and executing commands from chat.

-Sub/Cheer/Channelpoints interaction.

-Playing Images/Sounds/Videos obs with size and position customization.

-Storing Commands/Chat keywords , Media info , Tokens in an SQLite database.

-Being able to view chat, events, viewercount, obs and twitch connection status and change the database tables via an UI.
```




        FUTURE UPDATES !!!

```
UI:
        start/stop (stop done)
        database management (done)
        media folder viewing tool
        possible .env management (channel to view, obs scene) or prob move theese to a db and put it on the config placeholder
```




        CAUTION !!!

NEVER share your .env file as it contains private information.


The database file is created by the code upon its first run. Before that, create a .env file with this structure (you can create a txt file and rename it .env):

```
BOT_USERNAME=The Twitch username of the bot account.
BOT_TOKEN=The Twitch access token for the bot account.
BOT_REFRESH=The Twitch refresh token for the bot account.


CLIENT_ID=The Client ID of the Twitch application.
CLIENT_SECRET=The Client Secret of the Twitch application.


CHANNEL=The Twitch user ID of the streamer/channel (CAUTION not username, it needs the number id).
CHANNEL_TOKEN=The Twitch access token for the streamer/channel account.
CHANNEL_REFRESH=The Twitch refresh token for the streamer/channel account.


BOT_ID=The Twitch user ID of the bot account (CAUTION not username, it needs the number id).
OWNER_ID=The Twitch user ID of the bot/application owner (CAUTION not username, it needs the number id).


OBS_HOST=The IP address or hostname of the computer running OBS (if this is all done on the same pc you can put localhost).
OBS_PORT=The WebSocket port used by OBS.
OBS_PASSWORD=The password used to authenticate with the OBS WebSocket server.


SCENENAME=The name of the OBS scene that the bot uses to display media.
```


BOT_TOKEN, BOT_REFRESH, CHANNEL_TOKEN, CHANNEL_REFRESH get loaded into the database and future tokens will be stored in the database. So PLEASE, in case you need to delete the database, change these values in .env to the current values stored in the database, as .env holds the last values you wrote, not necessarily the current valid tokens.




        TAKE INTO ACCOUNT BEFORE SETUP !!!

The SETUP part only concerns the files. There is additional setup needed, such as the .env setup explained above. Besides getting the .env information, the only things needed are the creation of a Twitch application (needed for .env) and the setup of the OBS WebSocket.

For the obs websocket the options are on Tools -> Websocket Server settings -> Then enable the WebSocket Server and input a port (i reccommend also enabling the authentication and creating a password).


As for the tokens for the bot token i used these scopes:
user:read:chat user:write:chat

And for the channel token i used these scopes:
channel:read:redemptions bits:read channel:read:subscriptions moderator:read:followers moderator:read:chatters channel:manage:redemptions


If you make a Twitch account for the bot (HEAVILY RECOMMENDED) then you must make it moderator in the channel (CHANNEL in .env).




        SETUP !!!

Down here i explain how to set up this for the first time and what you need to do to run it:

```
(Installation)

Install your python version of choice, for the development of this project i used version 3.11.9 .

Create virtual environment:
python -m venv .venv

Activate virtual environment:
.venv\Scripts\activate

Install project dependencies:
pip install -r requirements.txt

Deactivate virtual environment:
deactivate


(To run the code) CAUTION: you need to complete the AFTER SETUP section to be able to run the code

Activate virtual environment:
.venv\Scripts\activate

Run the bot:
python main.py

Deactivate virtual environment (after you have shut off the bot):
deactivate
```


        AFTER SETUP !!!

This part contains the information on the files not created by the SETUP process.

The file structure is (inside the folder you have created the virtual environment, NOT the virtual environment folder):

```
.env
main.py
database.db (created automatically by main.py & database.py)
database.py
obs/
├── obs.py
├── obsmanager.py
├── images/
├── sounds/
└── videos/
ui/
└──ui.py
```

This code takes most of its information from an SQLite database, althrough i provide a way to view/change the information in the UI (basic view/add row/erase row) if you want a better database control or an independent app there are tons of free SQLite-compatible database viewers. I used DB Browser for SQLite while developing this program(I did change to the UI when i made it ver 2.0).
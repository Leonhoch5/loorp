# loorp for Claude

One thing to install, then Claude always has your newest values. Nothing to export, import or choose. You just ask: "Why was my recovery low on Tuesday?" or "Which evenings are good for my sleep?"

![The question at the top of the app, and the connection under Me](../docs/images/app_claude.png)

## Set it up

1. Install `loorp.mcpb` in the Claude app on your computer: double-click it, or Settings, Extensions, Advanced settings, Install Extension.
2. Say to Claude: **open loorp**. It gives you the address of the app, `http://localhost:47615`. Open it in Chrome or Edge. In the menu of the browser you can install it as an app of its own.
3. The app asks once whether Claude may have your values. Press **Yes**.

From then on the app hands over the newest values after every change and after every fetch from the band. If Claude is closed, the app still opens, and sends what is new as soon as Claude is back. **Ask Claude** on every page opens Claude with a fitting question already typed. You only press send.

Always use this address, not the file `loorp.html`: a browser keeps the data of each address separately. To move over, use **Save everything** under Me, Files in the old one and **Load a saved person** in the new one, once.

## Your Strava workouts, if you want

The app takes them over: type, times, distance, power, and the pulse where the band has none. Once:

1. Open [strava.com/settings/api](https://www.strava.com/settings/api). Strava wants a subscription for that. If you have an app there for another project, use it and change nothing: [Strava allows](https://developers.strava.com/docs/authentication/) `localhost` in addition to the domain of the app. If not, create one, with `localhost` as **Authorization Callback Domain**.
2. In loorp: Me, Strava, **Connect with Strava**. Copy Client ID and Client Secret there, and say yes at Strava.

**Calculating with this data is against Strava's rules**, and Strava could take the key away. Under Me, Strava you can choose **Only show them** instead. Claude does not get them from loorp in either case. [What is taken from where](../docs/app.md#strava).

Two projects with one key share its limit of questions. Whether they can also throw each other out when a key is renewed, Strava does not say. If the other one is suddenly not connected any more, connect it again there. **Disconnect** asks whether to end it only here or at Strava too. The second ends every access with this key. Several people on one computer can use the same app at Strava, but Strava first has to raise its limit from 1 to 10 athletes, in the same settings.

## On the phone

On the phone there is no extension. There **Ask Claude** opens the share menu with your question and your last 30 days. Always up to date on the phone too would need a server on the internet that holds your health data. That was not built on purpose.

## What Claude can ask for

| Tool | Gives |
|---|---|
| `loorp_open` | the address of the app |
| `loorp_overview` | the wearer, VO2max, training, the training plan of the next two weeks, averages, the newest day, limits of the numbers |
| `loorp_days` | one row per day, up to 90 days |
| `loorp_workouts` | workouts with effort, pulse, distance, power |
| `loorp_plan` | the whole training plan that is still to come |
| `loorp_save_plan` | proposes a training plan, see below |

Claude can read, and it can propose a training plan. It cannot change or delete anything in loorp.

## A training plan from Claude

Give Claude your plan as a photo, a PDF or text and write: **put this into loorp**. Or let Claude make or change one. The plan waits in the app until you have looked at it and pressed **Use this plan**. If the app is closed, it waits until you open it. [What loorp does with it](../docs/app.md#a-plan-that-you-already-have)

## What happens to your data

- The extension runs a small web server that only this computer can reach. Other devices in your network cannot, and other websites in your browser cannot read from it or write to it. It goes online only when you have connected Strava, and only to strava.com.
- It keeps one file per person in the folder `.loorp` of your home folder, readable for your user only: one row per day, workouts, journal tags, your first name as you typed it, age, sex and weight. No single minutes, no free notes. It is not encrypted, so another program running as you could read it.
- Without your Yes nothing is handed over. **Disconnect** under Me, Claude deletes the file, and so does deleting the person. Removing the extension from Claude does not, so press Disconnect first.
- With Strava: the keys lie in `strava.json` in the same folder, readable for your user only, not encrypted. The workouts are only in the browser, for 7 days at most, without map and places. **Disconnect** under Strava deletes both, and ends the access at Strava too if you want.
- A training plan that Claude proposes lies in the same folder until you have decided, then it is deleted.
- What Claude reads becomes part of the chat and so goes to Anthropic, like everything you type.

## Building and checking

`python3 build.py` packs `loorp.mcpb` with the app from `../app/loorp.html`. `node test.mjs` unpacks it, talks to it the way Claude Desktop does, and tries to misuse it. `python3 test_app.py` runs the whole chain with the real app in a real browser. The manifest was checked against the official schema 0.3 of the [MCPB format](https://github.com/modelcontextprotocol/mcpb).

Installed in a real Claude app on 31 December 2026, it answers and gives the address of the app. **Not done: a real band.** The automatic tests ran on Linux only.

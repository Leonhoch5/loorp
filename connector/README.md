# loorp for Claude

Lets Claude Desktop look up your days, sleep, workouts, VO2max and journal tags by itself. Then you can just ask: "Why was my recovery low on Tuesday?" or "Which evenings are good for my sleep?"

## Set it up

1. Install `loorp.mcpb` in Claude Desktop: double-click it, or Settings, Extensions, Advanced settings, Install Extension.
2. Choose the folder in which the loorp file will be. The default is your downloads folder.
3. In the loorp app on the same computer: Me, Claude, then **Save file**. In Chrome and Edge, **Update a folder by itself** writes the file again after every fetch from the band.
4. Ask Claude something about your data.

On the phone there is no connector. Use **Share with Claude** or **Copy for Claude** in the app instead. A connector for the phone would need a server on the internet that holds your health data. That was not built on purpose.

## What it can do

| Tool | Gives |
|---|---|
| `loorp_overview` | the wearer, VO2max, training, averages, the newest day, limits of the numbers |
| `loorp_days` | one row per day, up to 90 days |
| `loorp_workouts` | workouts with effort, pulse, distance, power |

## What it does with your data

- It only reads, only files called `loorp-for-claude*.json`, only in the folder you chose. It cannot write, delete or go online.
- What Claude reads becomes part of the chat and so goes to Anthropic, like everything you type.
- The file has one row per day, workouts and journal tags, your first name as you typed it, age, sex and weight. No single minutes, no free notes.

## Building and checking

`python3 build.py` packs `loorp.mcpb`. `node test.mjs <file saved by the app>` unpacks it and talks to it the way Claude Desktop does. The manifest was checked against the official schema 0.3 of the [MCPB format](https://github.com/modelcontextprotocol/mcpb).

**Not done: it was never installed in a real Claude Desktop.**

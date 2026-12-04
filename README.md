# Prompt Engineering Accelerator for AI

## Mastering the Techniques, Patterns, and Strategies Behind High-Performance AI Prompting ##

These instructions will guide you through configuring a GitHub Codespaces environment that you can use to do the labs. 

**1. Change your codespace's default timeout from 30 minutes to longer (60 for half-day sessions, 90 for deep dive sessions).**
To do this, when logged in to GitHub, go to https://github.com/settings/codespaces and scroll down on that page until you see the *Default idle timeout* section. Adjust the value as desired.

![Changing codespace idle timeout value](./images/prompt-accel1.png?raw=true "Changing codespace idle timeout value")

**2. Click on the button below to start a new codespace from this repository.**

Click here ➡️  [![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/skillrepos/prompt-accel?quickstart=1)

**3. Then click on the option to create a new codespace.**

![Creating new codespace from button](./images/prompt-accel2.png?raw=true "Creating new codespace from button")

This will run for a long time while it gets everything ready.

If VS Code asks **"Do you trust the authors of the files in this folder?"**, click **Trust Folder & Continue**. The setup scripts and the terminal can't run until you do.

After the initial startup, it will run a script to setup the python environment and install needed python pieces. This will take several more minutes to run. It will look like this while this is running.

![Final prep](./images/prompt-accel3.png?raw=true "Final prep")

The codespace is ready to use when you see a prompt like the one shown below in its terminal.

![Ready to use](./images/prompt-accel4.png?raw=true "Ready to use")


**4. Open up the *labs.md* file so you can follow along with the labs.**
You can either open it in a separate browser instance or open it in the codespace. 

![Opening labs](./images/prompt-accel23.png?raw=true "Opening labs")

**Now, you are ready for the labs!**


## Troubleshooting

- **Lab 6: errors importing `fastmcp` or `mcp` after an upgrade** - your codespace was created from an older version of this repo. Reinstall the pinned versions in place:

```
pip install --force-reinstall -r requirements.txt
```

  Then re-run `python mcp_server.py`. Codespaces created from the current repo do not hit this.

- **Model calls fail after you reopen a stopped codespace** — Ollama may not have restarted. Run `bash scripts/post_attach_ollama.sh` in the terminal, wait for the warmup to finish, then continue.

- **The first model call is slow (Labs 2, 3, 5, 6 codespace steps)** — `granite4:3b` is loading. Later calls in the same session are fast.

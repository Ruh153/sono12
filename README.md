# sono12

Converts downloaded **next-sekai** levels from current Sonolus into collections for
**Sonolus 0.8.13** (iOS 12) with the **PJSekai+** engine. It runs on GitHub, so no computer is needed.

No songs or game assets are stored in this repository.

## Keep your files private
Put `.scp` files **only** in a **draft** release. Never press *Publish release* on it,
and never commit `.scp` files to the repository.

## One-time setup
1. Open [New release](https://github.com/Ruh153/sono12/releases/new).
2. Create the tag `inbox` and use `inbox` as the title.
3. Attach your template: an old-app export with exactly one PJSekai+ level,
   named `template.scp` or `Temp.scp`.
4. Press **Save draft**.

## Converting
1. In current Sonolus, play a level once, save it to a collection and export it.
2. Open [Releases](https://github.com/Ruh153/sono12/releases), edit the `inbox` draft,
   attach the export and press **Save draft**.
3. Open [Convert charts](https://github.com/Ruh153/sono12/actions/workflows/convert.yml),
   press **Run workflow** and wait for the green tick.
4. Reload the draft and download the `converted-...scp` file.
5. In Sonolus 0.8.13: **Collections → Import**.

If a button is missing on a phone, request the desktop site in your browser.
Every export in the draft is converted on each run, so remove old ones when done.

## Limits
- Tested in play with one chart (Teo Expert).
- Guides, changing scroll speeds and rarer note types are less tested or unsupported.
  Skipped items are listed as `warnings` in the run log.
- Run logs are public in a public repository; they show file and level names.

## On a computer
`python3 convert.py export.scp template.scp output.scp`

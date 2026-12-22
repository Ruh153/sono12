# Play new charts on old Sonolus

This turns a chart from today's Sonolus into one that works on **Sonolus 0.8.13** (iOS 12).
All you need is a phone.

> **Important:** only upload your files to the `inbox` **draft**.
> Never press **Publish** on it, or your songs become public.

## Set up (only once)

1. Open [the inbox page](https://github.com/Ruh153/sono12/releases/new?tag=inbox&title=inbox).
2. Attach your `Temp.scp` (an old-app export with **one** PJSekai+ level).
3. Press **Save draft**.

## Add a new song

1. **Get the chart.** In new Sonolus, play a level once, save it to a collection, then export it.
2. **Upload it.** Open [Releases](https://github.com/Ruh153/sono12/releases), edit the `inbox` draft,
   attach the file and press **Save draft**.
3. **Convert it.** Open [Convert charts](https://github.com/Ruh153/sono12/actions/workflows/convert.yml),
   press **Run workflow** and wait for the green tick ✅.
4. **Download it.** Reload the draft and download the file starting with `converted-`.
5. **Play it.** In Sonolus 0.8.13, go to **Collections → Import**.

## If something goes wrong

| Problem | What to do |
| --- | --- |
| No **Run workflow** button | Request the desktop site in your browser. |
| `no downloaded levels` | Play the level first, then export it again. The file should be several MB. |
| Red ✕ for another reason | Open the failed run and read the last lines of the log. |
| Some notes are missing | Newer note types may not be supported yet. Check the log for `warnings`. |

Run logs in this repository are public and show file and level names.

# D23 accountability on SharePoint

It starts empty, uses each person's sign-in name, and saves to one file on the site: `d23-data.txt` in Documents. The supply system and the signed paperwork stay the official record.

## Set it up

1. Open [d23-app.txt](d23-app.txt), press **Copy raw file**, paste into Notepad, and save as `d23-app`.
2. Upload it to the site's **Documents**, not inside a folder.
3. Make a new page with the **Modern Script Editor** web part and press **Edit markup**.
4. Open [d23-paste-this.txt](d23-paste-this.txt), press **Copy raw file**, paste it in and save.
5. Give the page a title, publish it and refresh.
6. Press **Start with an empty list**.

## Try it before using real numbers

1. **Settings**: add a made-up line, `1630000000001, Test wheel`.
2. **Log an issue** with document number `X999WT63570001`.
3. Refresh. The entry should still be there with your name on it.
4. To start clean, delete `d23-data.txt` from Documents and refresh.

## Everyday use

| When | Do this |
| --- | --- |
| A wheel arrives | **Log an issue**. The next D23 matches it by document number |
| A new D23 comes out | Open the W&T tab, clear filters, Ctrl+A, Ctrl+C. **Import D23**, paste, tick whole tab, **Preview changes**, read it, **Apply and log** |
| First import | Press **Mine** beside each stock number your shop tracks |
| You hand something back | **Turn in**, scan the tag, condition code, who took it, signed paperwork |

## What can go wrong

| What you see | Fix |
| --- | --- |
| Not saved, code 403 | Refresh. If it stays, you need edit rights to Documents |
| Someone else just changed this | Close it, check the record, try again |
| Stock numbers shortened by Excel | Set the column to Number, 0 decimals, and copy again |
| Document numbers that can't be read | Fix those cells and copy again. Nothing closes until then |
| `d23-data.txt` is damaged | Documents, three dots, **Version history**, restore the last good one |
| Wrong import applied | Same: restore the version from before it |

Anyone who can edit Documents can also change the files directly, so keep edit rights to the people who need them. Version history shows who changed what.

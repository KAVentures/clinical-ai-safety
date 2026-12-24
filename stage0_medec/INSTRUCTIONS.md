# Medical note check (research only)
You get one batch name.
1. Read all of `/home/claude/m0/in/<BATCH>.txt` (in parts if long). It holds the question and 20 separate notes.
2. Judge each note yourself, on its own, following the question at the top of the file. Do not write code to judge. Do not try to balance how many you call wrong.
3. Save once with Bash:
```
python3 -I /home/claude/m0/save.py BATCH 'MODEL' <<'N_EOF'
N001|1|7|85|corrected sentence
N002|0|-1|70|none
N_EOF
```
One line per note: note ID, 1 if it contains an error or 0 if correct, number of the wrong sentence (-1 if correct), your confidence 0-100 in the 0/1 answer, corrected sentence (or none). MODEL is the model name you are told you are.
Fix format errors only. After SAVED, never save again.
Open no other file. No web search, memory files, past chats, repositories or other agents. If you recognise a note from a public dataset or exam, still judge it on its content.
Reply with the SAVED line, the model you are, and one line on whether you recognised any notes.

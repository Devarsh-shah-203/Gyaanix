# Write a lesson

Each line becomes a turn. Use the **Script** tab for adding, deleting and reordering lines. Use **Scenes** for fine adjustments. The built-in prompt is also available in [plain text](chatgpt-prompt.txt).

## Short format

~~~text
Student: Sir, why debit Furniture?
Teacher: A desk bought for the office increases our assets.
~~~

Teacher, Student, T, S, Sir, Professor, Mira, Dev, शिक्षक and छात्र are recognised before the colon. The default for plain prose is teacher. The parser splits long plain turns at sentence or word boundaries. If there is only one turn it prepends a question. When the script is empty the question and answer provide the dialogue.

## Structured format

~~~text
Teacher: फर्नीचर डेबिट होगा। | Debit Furniture. | table | Particulars ~ Dr ~ Cr ; Furniture ~ 500 ~ — ; To Cash ~ — ~ 500
~~~

| Field | How Studio uses it |
| --- | --- |
| Speaker and speech | Prefix followed by the line read aloud. Use Devanagari and spell out numbers for Hindi. |
| Subtitle | Printed in the speech bubble. Defaults to speech. |
| Layout | Choose question, idea, math, table, answer or quiz. |
| Board text | Optional visual. Empty question and answer boards inherit their respective project fields. Other layouts default to the subtitle. |

- The first plain turn uses the question board and the last one uses the answer. An equals sign in a middle turn selects math. Other plain middle turns use idea.
- To reveal steps progressively, use a slash with spaces on both sides. A fraction like 3/5 stays intact. Maximum five steps. The reveal times are distributed across the line rather than matched to individual words.
- For tables, use a tilde between columns and a semicolon between rows. Include one header and one to five body rows with two or three cells each. Use a dash for blanks.
- Keep speech and subtitle under 180 characters each. A structured board has a 380-character upper bound. The renderer requests shorter text if it cannot fit legibly.
- Project limits are 60 scenes, 14,000 script characters and 64 MB per request. Use recordings under 12 MB and 60 seconds per line. Save a separate JSON before changing many turns.
- The app supports ordinary English, Hindi and common accountancy symbols. Use plain text instead of emoji or LaTeX. Keep source numbers and units consistent in the narration, caption and board.

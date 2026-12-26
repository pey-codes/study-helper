# Study Helper

An AI study buddy that remembers your conversation while you learn, explains things simply, and checks your understanding with questions.

**Live demo:** https://study-helper-qzo8.onrender.com

> The free server sleeps when idle, so the first load can take about 30 seconds.

## The problem
When you study, you build up context: what you're learning, what you already understand and where you got stuck. Starting from zero each time is frustrating. I built Study Helper to keep that context within a conversation, so a learner can ask follow-up questions and carry on without repeating themselves.

## Who it's for
Anyone who wants to learn something or get something explained until they understand it. Learning is for everyone, not only school children.

## What it does
- Explains topics in a simple way, with a short example
- Asks a question at the end to check understanding
- Remembers the conversation, so follow-up questions make sense
- Gives every visitor their own private chat history
- Shows a clear message when something goes wrong, instead of crashing

## How it works
A message goes through four parts:

1. **Frontend:** an HTML and JavaScript page where the learner types.
2. **Backend:** a FastAPI server that checks the message and decides what to do.
3. **Database:** SQLite stores each message, tagged with the visitor's ID.
4. **AI:** the Gemini API writes the reply.

The journey of one message:
1. The learner types a message and the page sends it, along with a random visitor ID kept in the browser.
2. The backend validates it (rejects empty or oversized messages).
3. It loads that visitor's earlier messages from the database.
4. It sends the history and the new message to Gemini, with a system prompt that makes it act as a study helper.
5. It saves both the message and the reply, only after Gemini has answered.
6. The page shows the reply.

The AI has no memory of its own. The app re-sends the saved history every time, and that is what makes the conversation feel continuous.

## Built with
Python, FastAPI, SQLite, the Gemini API, HTML and JavaScript, deployed on Render.

## A bug I fixed
While adding the database, I pasted a new `CREATE TABLE` line instead of replacing the old one. The extra line sat outside any function, so Python said `db` was not defined. I deleted the stray line and kept the corrected one inside `init_db()`. The lesson: a variable like `db` only exists inside its `with` block, so any line that uses it must stay inside that block.

## What I learned
- Reading error messages in the terminal and logs to find the real cause
- Keeping API keys out of GitHub with `.env` and `.gitignore`
- Handling slow or failed AI calls with a timeout, a retry and a friendly error message
- Giving each visitor their own data with a session ID

## Current limits and what I'd improve
- **The database resets on Render's free plan.** Conversations are kept while the app is running, but not after it restarts. Moving to a hosted database would fix this.
- **Replies can be slow when the AI service is busy.** The app waits up to 30 seconds and retries once before showing an error.
- **Voice:** I'd like to add a voice option, so the bot can read replies aloud and learners can speak their questions.

## Run it locally
1. Clone the repo and create a virtual environment.
2. Install the packages: `pip install -r requirements.txt`
3. Create a `.env` file with `GEMINI_API_KEY=your_key_here`
4. Start the server: `fastapi dev main.py`
5. Open `127.0.0.1:8000` in your browser.
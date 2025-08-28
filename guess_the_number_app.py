
import random
import time
import streamlit as st

# ---------- Page Setup ----------
st.set_page_config(page_title="🎯 Guess the Number", page_icon="🎯", layout="centered")

def init_game(low, high, max_attempts):
    st.session_state.secret = random.randint(low, high)
    st.session_state.low = low
    st.session_state.high = high
    st.session_state.max_attempts = max_attempts
    st.session_state.attempts = 0
    st.session_state.history = []
    st.session_state.done = False
    st.session_state.last_feedback = ""
    st.session_state.start_time = time.time()

# Initialize session state on first load
if "secret" not in st.session_state:
    init_game(1, 100, 10)

# ---------- Sidebar Controls ----------
st.sidebar.title("⚙️ Game Settings")
difficulty = st.sidebar.radio(
    "Choose difficulty",
    ["Easy (1-50)", "Medium (1-100)", "Hard (1-500)", "Custom"],
    index=1
)

# Default values based on difficulty
if difficulty == "Easy (1-50)":
    d_low, d_high, d_attempts = 1, 50, 8
elif difficulty == "Medium (1-100)":
    d_low, d_high, d_attempts = 1, 100, 10
elif difficulty == "Hard (1-500)":
    d_low, d_high, d_attempts = 1, 500, 12
else:  # Custom
    d_low, d_high, d_attempts = st.session_state.low, st.session_state.high, st.session_state.max_attempts

if difficulty == "Custom":
    c1, c2 = st.sidebar.columns(2)
    with c1:
        new_low = st.number_input("Lowest number", min_value=-10_000, max_value=10_000, value=int(d_low), step=1)
    with c2:
        new_high = st.number_input("Highest number", min_value=-9_999, max_value=10_000, value=int(d_high), step=1)
    max_attempts = st.sidebar.slider("Max attempts", min_value=3, max_value=30, value=int(d_attempts), step=1)
    # Ensure range is valid
    if new_low >= new_high:
        st.sidebar.error("Lowest number must be less than highest number.")
    chosen_low, chosen_high, chosen_attempts = int(new_low), int(new_high), int(max_attempts)
else:
    chosen_low, chosen_high, chosen_attempts = d_low, d_high, d_attempts

# Button to apply settings (restarts game)
if st.sidebar.button("🔄 Start New Game with These Settings"):
    init_game(chosen_low, chosen_high, chosen_attempts)
    st.sidebar.success("New game started!")

st.sidebar.markdown("---")
if st.sidebar.button("🚮 Reset Current Game"):
    init_game(st.session_state.low, st.session_state.high, st.session_state.max_attempts)
    st.sidebar.info("Game reset.")

# ---------- Main UI ----------
st.title("🎯 Guess the Number")
st.caption("I'm thinking of a number. Can you guess it?")

range_text = f"{st.session_state.low} to {st.session_state.high}"
st.markdown(f"**Range:** {range_text}  •  **Max Attempts:** {st.session_state.max_attempts}")

# Attempts and progress
attempts_left = st.session_state.max_attempts - st.session_state.attempts
st.progress((st.session_state.attempts) / st.session_state.max_attempts)
st.write(f"Attempts: **{st.session_state.attempts} / {st.session_state.max_attempts}**  —  **{attempts_left}** left")

# Input
guess = st.number_input(
    "Enter your guess",
    min_value=int(st.session_state.low),
    max_value=int(st.session_state.high),
    value=int((st.session_state.low + st.session_state.high) // 2),
    step=1,
    disabled=st.session_state.done
)
guess_btn = st.button("🧠 Submit Guess", disabled=st.session_state.done)

# Helper for feedback intensity
def heat(distance):
    if distance == 0:
        return "🎉 Correct!"
    if distance <= max(1, (st.session_state.high - st.session_state.low) * 0.02):
        return "🔥 Scorching (very close)"
    if distance <= max(2, (st.session_state.high - st.session_state.low) * 0.05):
        return "🌶️ Hot"
    if distance <= max(5, (st.session_state.high - st.session_state.low) * 0.1):
        return "🙂 Warm"
    return "🧊 Cold"

# Process guess
if guess_btn and not st.session_state.done:
    st.session_state.attempts += 1
    distance = abs(int(guess) - st.session_state.secret)
    direction = "⬇️ Lower" if guess > st.session_state.secret else ("⬆️ Higher" if guess < st.session_state.secret else "✅")
    feedback = f"{heat(distance)} — Try {direction}" if distance != 0 else "🎉 You got it!"
    st.session_state.history.append({"attempt": st.session_state.attempts, "guess": int(guess), "feedback": feedback})
    st.session_state.last_feedback = feedback

    if distance == 0:
        st.session_state.done = True
        elapsed = time.time() - st.session_state.start_time
        st.success(f"Correct! The number was **{st.session_state.secret}**. You solved it in **{st.session_state.attempts}** attempts and **{elapsed:.1f}s**.")
        st.balloons()
    elif st.session_state.attempts >= st.session_state.max_attempts:
        st.session_state.done = True
        st.error(f"Out of attempts! The number was **{st.session_state.secret}**. Better luck next time!")

# Hint section
with st.expander("💡 Need a hint?"):
    if st.session_state.done:
        st.info("Game over. Start a new game for fresh hints!")
    else:
        parity = "even" if st.session_state.secret % 2 == 0 else "odd"
        mid = (st.session_state.low + st.session_state.high) // 2
        region = "upper half" if st.session_state.secret > mid else "lower half"
        st.write(f"• It's an **{parity}** number.")
        st.write(f"• It's in the **{region}** of the range.")
        # Dynamic narrowing hint after at least 3 attempts
        if st.session_state.attempts >= 3 and st.session_state.history:
            last_three = st.session_state.history[-3:]
            hi = max([h['guess'] for h in last_three])
            lo = min([h['guess'] for h in last_three])
            st.write(f"• Based on your last guesses, try between **{lo}** and **{hi}**.")

# History
if st.session_state.history:
    st.markdown("### 📜 Guess History")
    st.dataframe(st.session_state.history, use_container_width=True)

# Play again
if st.session_state.done:
    if st.button("▶️ Play Again"):
        init_game(st.session_state.low, st.session_state.high, st.session_state.max_attempts)
        st.toast("New round started!", icon="✅")

st.markdown("---")
st.caption("Built with ❤️ using Streamlit")

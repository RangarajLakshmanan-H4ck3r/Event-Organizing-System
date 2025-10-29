import streamlit as st
import sqlite3
from datetime import datetime

DB_PATH = "events.db"

# -----------------------
# Database functions
# -----------------------
def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS teams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            team_name TEXT NOT NULL,
            leader_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            members TEXT,
            event_name TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()

def add_team(team_name, leader_name, phone, members, event_name):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO teams (team_name, leader_name, phone, members, event_name, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (team_name, leader_name, phone, members, event_name, datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()

def get_all_teams():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM teams ORDER BY id ASC")
    rows = cur.fetchall()
    conn.close()
    return rows

def delete_team_by_phone(phone):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM teams WHERE phone = ?", (phone,))
    deleted = cur.rowcount
    conn.commit()
    conn.close()
    return deleted

def delete_team_by_id(team_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM teams WHERE id = ?", (team_id,))
    deleted = cur.rowcount
    conn.commit()
    conn.close()
    return deleted

# -----------------------
# Page: Registration
# -----------------------
def registration_page():
    st.title("🏠 Event Registration")
    st.subheader("Register Your Team")

    with st.form("registration_form", clear_on_submit=True):
        team_name = st.text_input("Team Name")
        leader_name = st.text_input("Team Leader Name")
        phone = st.text_input("Phone Number (unique)")
        members = st.text_area("Team Members (comma separated)")
        event_name = st.text_input("Event Name", value="General Event")
        submitted = st.form_submit_button("Register Team")

        if submitted:
            if not team_name or not leader_name or not phone:
                st.error("Please fill in all the required fields.")
            else:
                try:
                    add_team(team_name, leader_name, phone, members, event_name)
                    st.success("🎉 Registration completed successfully!")
                    st.balloons()
                except Exception as e:
                    st.error(f"Error: {e}")

    # Navigation button outside form
    if st.button("➡ Go to Dashboard"):
        st.session_state["page"] = "dashboard"
        st.rerun()

# -----------------------
# Page: Dashboard
# -----------------------
def dashboard_page():
    st.title("📋 Team Dashboard")
    st.caption("View all registered teams and manage deletions.")

    teams = get_all_teams()
    if not teams:
        st.info("No teams registered yet.")
        if st.button("⬅ Go to Registration"):
            st.session_state["page"] = "registration"
            st.rerun()
        return

    st.subheader(f"Total Teams: {len(teams)}")

    # Display table
    data = []
    for r in teams:
        data.append({
            "ID": r["id"],
            "Team Name": r["team_name"],
            "Leader": r["leader_name"],
            "Phone": r["phone"],
            "Members": r["members"],
            "Event": r["event_name"],
            "Created": r["created_at"][:19].replace("T", " ")
        })
    st.dataframe(data, use_container_width=True)

    st.markdown("---")
    st.subheader("🗑 Delete Teams (Checkbox Method)")
    st.write("Select the teams you want to delete and click **Delete Selected**.")

    selected_ids = []
    for r in teams:
        if st.checkbox(
            f"Delete → {r['team_name']} (Leader: {r['leader_name']}, Phone: {r['phone']})",
            key=f"chk_{r['id']}"
        ):
            selected_ids.append(r["id"])

    if st.button("🗑 Delete Selected"):
        if not selected_ids:
            st.info("No teams selected.")
        else:
            deleted_count = 0
            for team_id in selected_ids:
                delete_team_by_id(team_id)
                deleted_count += 1
            st.success(f"✅ Deleted {deleted_count} team(s).")
            st.rerun()

    st.markdown("---")
    st.subheader("📱 Delete by Phone Number")

    with st.form("delete_phone_form"):
        phone_del = st.text_input("Enter Phone Number")
        confirm = st.checkbox("Confirm deletion")
        submitted = st.form_submit_button("Delete by Phone")

        if submitted:
            if not phone_del:
                st.error("Enter phone number.")
            elif not confirm:
                st.error("Please confirm deletion.")
            else:
                deleted = delete_team_by_phone(phone_del)
                if deleted:
                    st.success(f"Deleted {deleted} team(s).")
                    st.rerun()
                else:
                    st.warning("No team found with that number.")

    st.markdown("---")
    if st.button("⬅ Back to Registration"):
        st.session_state["page"] = "registration"
        st.rerun()

# -----------------------
# Main App
# -----------------------
def main():
    st.set_page_config(page_title="Event Organizer", layout="centered")
    init_db()

    # Initialize page in session state
    if "page" not in st.session_state:
        st.session_state["page"] = "registration"

    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.radio("Go to", ["🏠 Register Team", "📋 Dashboard / Delete"])
    if page == "🏠 Register Team":
        st.session_state["page"] = "registration"
    else:
        st.session_state["page"] = "dashboard"

    # Render page
    if st.session_state["page"] == "registration":
        registration_page()
    else:
        dashboard_page()

if __name__ == "__main__":
    main()

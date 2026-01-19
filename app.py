import streamlit as st
from pathlib import Path
import json
import random
from datetime import datetime
import string
import pandas as pd

# ---------------- CONFIG ----------------
DATABASE = "library.json"

# ---------------- HELPERS ----------------
def load_data():
    default_data = {"Books": [], "Members": [], "Message": []}

    if Path(DATABASE).exists():
        with open(DATABASE, "r") as f:
            content = f.read().strip()
            data = json.loads(content) if content else default_data

            # Ensure all keys exist (prevents KeyError)
            data.setdefault("Books", [])
            data.setdefault("Members", [])
            data.setdefault("Message", [])

            # Fix numeric values
            for book in data.get("Books", []):
                book["Copies"] = int(book.get("Copies", 0))
                book["Availability"] = int(book.get("Availability", 0))

            return data

    return default_data



def save_data(data):
    with open(DATABASE, "w") as f:
        json.dump(data, f, indent=4)


def gen_id(prefix="B"):
    return prefix + "-" + ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))


# ---------------- LOAD DATA ----------------
data = load_data()

# ---------------- UI ----------------
st.set_page_config(page_title="Library Management", page_icon="📚")
st.title("📚 Library Management System")

menu = st.sidebar.selectbox(
    "Select Option",
    ["Add Book", "Add Member", "List Books", "List Members", "Borrow Book", "Return Book", "Leave Message"]
)

# ---------------- ADD BOOK ----------------
if menu == "Add Book":
    st.header("➕ Add New Book")

    book_name = st.text_input("Book Name")
    author = st.text_input("Author Name")
    title = st.text_input("Title Name")
    copies = st.number_input("Number of Copies", min_value=1, step=1)

    if st.button("Add Book"):
        if not book_name or not author or not title:
            st.warning("All fields required")
        else:
            book = {
                "Book ID": gen_id(),
                "Book Name": book_name.upper(),
                "Author Name": author.upper(),
                "Title Name": title.upper(),
                "Copies": int(copies),
                "Availability": int(copies),
                "Add On": datetime.now().strftime("%d-%m-%Y %H:%M:%S")
            }
            data["Books"].append(book)
            save_data(data)
            st.success("Book added successfully!")

# ---------------- ADD MEMBER ----------------
elif menu == "Add Member":
    st.header("👤 Add Member")

    name = st.text_input("Member Name")

    if st.button("Add Member"):
        if not name:
            st.warning("Name cannot be empty")
        else:
            member = {
                "Member ID": gen_id("M"),
                "Member Name": name.upper(),
                "Join Date": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
                "Borrowed Books": []
            }
            data["Members"].append(member)
            save_data(data)
            st.success("Member added successfully!")

# ---------------- LIST BOOKS ----------------
elif menu == "List Books":
    st.header("📚 All Books")

    if data["Books"]:
        st.dataframe(pd.DataFrame(data["Books"]), use_container_width=True)
    else:
        st.info("No books available")

# ---------------- LIST MEMBERS (FIXED HERE) ----------------
elif menu == "List Members":
    st.header("👥 All Members")

    if data["Members"]:
        formatted_members = []

        for member in data["Members"]:
            borrowed_list = member.get("Borrowed Books", [])

            # Extract only Book Names for UI
            book_names = []
            for item in borrowed_list:
                if isinstance(item, dict):
                    book_names.append(item.get("Book Name", ""))
                else:
                    book_names.append(str(item))

            formatted_members.append({
                "Member ID": member["Member ID"],
                "Member Name": member["Member Name"],
                "Join Date": member["Join Date"],
                "Borrowed Books": ", ".join(book_names) if book_names else "None"
            })

        st.dataframe(pd.DataFrame(formatted_members), use_container_width=True)

    else:
        st.info("No members available")

# ---------------- BORROW BOOK ----------------
elif menu == "Borrow Book":
    st.header("📖 Borrow Book")

    book_id = st.text_input("Book ID").strip()
    member_id = st.text_input("Member ID").strip()

    if st.button("Borrow"):
        book = next((b for b in data["Books"] if b["Book ID"] == book_id), None)
        member = next((m for m in data["Members"] if m["Member ID"] == member_id), None)

        if not book:
            st.error("Book not found")
        elif not member:
            st.error("Member not found")
        elif int(book["Availability"]) <= 0:
            st.warning("No copies available")
        elif any(b["Book ID"] == book_id for b in member["Borrowed Books"]):
            st.warning("You already borrowed this book")
        else:
            member["Borrowed Books"].append({
                "Book ID": book["Book ID"],
                "Book Name": book["Book Name"]
            })

            book["Availability"] = int(book["Availability"]) - 1
            save_data(data)
            st.success("Book borrowed successfully!")

# ---------------- RETURN BOOK ----------------
elif menu == "Return Book":
    st.header("🔁 Return Book")

    book_id = st.text_input("Book ID").strip()
    member_id = st.text_input("Member ID").strip()

    if st.button("Return"):
        book = next((b for b in data["Books"] if b["Book ID"] == book_id), None)
        member = next((m for m in data["Members"] if m["Member ID"] == member_id), None)

        if not book or not member:
            st.error("Invalid Book or Member ID")
        else:
            borrowed = member.get("Borrowed Books", [])
            for b in borrowed:
                if isinstance(b, dict) and b["Book ID"] == book_id:
                    borrowed.remove(b)
                    book["Availability"] = int(book["Availability"]) + 1
                    save_data(data)
                    st.success("Book returned successfully!")
                    break
            else:
                st.warning("This member didn't borrow this book")

# ---------------- MESSAGE ----------------
elif menu == "Leave Message":
    st.header("💬 Leave a Message")

    member_id = st.text_input("Member ID").strip()
    message = st.text_area("Your Message")

    if st.button("Submit Message"):
        member = next((m for m in data["Members"] if m["Member ID"] == member_id), None)

        if not member:
            st.error("Member not found")
        elif not message.strip():
            st.warning("Message cannot be empty")
        else:
            data["Message"].append({
                "Member ID": member_id,
                "Member Name": member["Member Name"],
                "Message": message,
                "Date": datetime.now().strftime("%d-%m-%Y %H:%M:%S")
            })
            save_data(data)
            st.success("Message submitted successfully!")

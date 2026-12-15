import os
import streamlit as st
import pandas as pd

# Page setup
st.set_page_config(page_title="Contact Manager", page_icon="📇")

CSV_FILE = "contacts.csv"
GROUPS = ["Family", "Friends", "Work", "School","Game" ,"Other"]

SAMPLE_CONTACTS = [
    {"Name": "Maria Santos", "Phone": "0917-123-4567", "Email": "maria@email.com", "Group": "Family"},
    {"Name": "Juan Dela Cruz", "Phone": "0918-234-5678", "Email": "juan@email.com", "Group": "Work"},
    {"Name": "Ana Reyes", "Phone": "0919-345-6789", "Email": "ana@email.com", "Group": "Friends"},
    {"Name": "Carlo Mendoza", "Phone": "0920-456-7890", "Email": "carlo@email.com", "Group": "School"},
    {"Name": "Sofia Lim", "Phone": "0921-567-8901", "Email": "sofia@email.com", "Group": "Work"},
]


# Save contacts list to contacts.csv
def save_contacts(contacts_list):
    df = pd.DataFrame(contacts_list, columns=["Name", "Phone", "Email", "Group"])
    df.to_csv(CSV_FILE, index=False)


# Load contacts from contacts.csv (or create it with sample data on first run)
def load_contacts():
    if os.path.exists(CSV_FILE):
        df = pd.read_csv(CSV_FILE, dtype=str).fillna("")
        return df.to_dict("records")
    else:
        save_contacts(SAMPLE_CONTACTS)
        return SAMPLE_CONTACTS.copy()


# Load contacts into session state
if "contacts" not in st.session_state:
    st.session_state.contacts = load_contacts()

contacts = st.session_state.contacts

# --- Title ---
st.title("📇 Contact Manager")
st.write("A simple app to organize, search, and manage your contacts.")

# Show temporary success message
if "message" in st.session_state:
    st.success(st.session_state.message)
    del st.session_state.message

# --- Metric Cards ---
total_contacts = len(contacts)

used_groups = set()
for contact in contacts:
    used_groups.add(contact["Group"])
total_groups = len(used_groups)

col1, col2 = st.columns(2)
col1.metric("Total Contacts", total_contacts)
col2.metric("Contact Groups", total_groups)

st.divider()

# --- Tabs ---
tab1, tab2, tab3 = st.tabs(["📋 Contact List", "➕ Add Contact", "✏️ Edit / Delete"])

# ==========================================
# TAB 1: SEARCHABLE CONTACT LIST & BAR CHART
# ==========================================
with tab1:
    search = st.text_input("Search contacts (name, phone, email, or group)")
    group_filter = st.selectbox("Filter by group", ["All"] + GROUPS)

    filtered_contacts = []
    for contact in contacts:
        if group_filter != "All" and contact["Group"] != group_filter:
            continue

        search_lower = search.strip().lower()
        if (
            search_lower in contact["Name"].lower()
            or search_lower in contact["Phone"].lower()
            or search_lower in contact["Email"].lower()
            or search_lower in contact["Group"].lower()
        ):
            filtered_contacts.append(contact)

    st.subheader(f"Contacts ({len(filtered_contacts)})")

    if len(filtered_contacts) == 0:
        st.info("No matching contacts found.")
    else:
        st.dataframe(filtered_contacts, use_container_width=True)

    st.subheader("Contacts by Group")
    if len(contacts) == 0:
        st.info("Add a contact to see the chart.")
    else:
        df = pd.DataFrame(contacts)
        group_counts = df["Group"].value_counts()
        st.bar_chart(group_counts)

# ==========================================
# TAB 2: ADD A NEW CONTACT
# ==========================================
with tab2:
    st.subheader("Add New Contact")

    with st.form("add_form", clear_on_submit=True):
        name = st.text_input("Full Name")
        phone = st.text_input("Phone Number (e.g., 0917-123-4567)")
        email = st.text_input("Email Address (e.g., name@email.com)")
        group = st.selectbox("Contact Group", GROUPS)

        add_button = st.form_submit_button("Add Contact")

        if add_button:
            name = name.strip()
            phone = phone.strip()
            email = email.strip()
            clean_phone = phone.replace("-", "").replace(" ", "")

            if name == "" or phone == "" or email == "":
                st.error("Please fill in all fields.")
            elif not clean_phone.isdigit():
                st.error("Phone number should only contain numbers, spaces, or dashes.")
            elif "@" not in email or "." not in email:
                st.error("Please enter a valid email address.")
            else:
                new_contact = {
                    "Name": name,
                    "Phone": phone,
                    "Email": email,
                    "Group": group,
                }
                st.session_state.contacts.append(new_contact)
                save_contacts(st.session_state.contacts)  # Save to CSV
                st.session_state.message = f"Added {name} to {group}."
                st.rerun()

# ==========================================
# TAB 3: EDIT OR DELETE A CONTACT
# ==========================================
with tab3:
    st.subheader("Edit or Delete Contact")

    if len(contacts) == 0:
        st.info("No contacts available to edit or delete.")
    else:
        contact_labels = []
        for i, contact in enumerate(contacts):
            contact_labels.append(f"{i + 1}. {contact['Name']} ({contact['Group']})")

        selected_label = st.selectbox("Choose a contact", contact_labels)
        selected_index = contact_labels.index(selected_label)
        current = contacts[selected_index]

        group_index = GROUPS.index(current["Group"]) if current["Group"] in GROUPS else 0

        with st.form(f"edit_form_{selected_index}"):
            edit_name = st.text_input("Full Name", value=current["Name"])
            edit_phone = st.text_input("Phone Number", value=current["Phone"])
            edit_email = st.text_input("Email Address", value=current["Email"])
            edit_group = st.selectbox("Contact Group", GROUPS, index=group_index)

            save_button = st.form_submit_button("Save Changes")

            if save_button:
                edit_name = edit_name.strip()
                edit_phone = edit_phone.strip()
                edit_email = edit_email.strip()
                clean_phone = edit_phone.replace("-", "").replace(" ", "")

                if edit_name == "" or edit_phone == "" or edit_email == "":
                    st.error("Please fill in all fields.")
                elif not clean_phone.isdigit():
                    st.error("Phone number should only contain numbers, spaces, or dashes.")
                elif "@" not in edit_email or "." not in edit_email:
                    st.error("Please enter a valid email address.")
                else:
                    st.session_state.contacts[selected_index] = {
                        "Name": edit_name,
                        "Phone": edit_phone,
                        "Email": edit_email,
                        "Group": edit_group,
                    }
                    save_contacts(st.session_state.contacts)  # Save to CSV
                    st.session_state.message = f"Updated {edit_name}."
                    st.rerun()

        st.divider()

        if st.button("🗑️ Delete Selected Contact"):
            removed = st.session_state.contacts.pop(selected_index)
            save_contacts(st.session_state.contacts)  # Save to CSV
            st.session_state.message = f"Deleted {removed['Name']}."
            st.rerun()
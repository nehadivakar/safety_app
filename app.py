import streamlit as st
import pandas as pd
from datetime import datetime
import os

# --- PAGE SETUP FOR MOBILE ---
st.set_page_config(page_title="Work Permit System", page_icon="🏭", layout="centered")

DATA_FILE = 'permits.csv'

# --- DATABASE SETUP ---
def load_data():
    if not os.path.exists(DATA_FILE):
        df = pd.DataFrame(columns=[
            "Permit ID", "Date", "Creation Time", "Engineer Name", 
            "Workers", "Location", "Work Type", "Hazards", "PPE Required", 
            "End Time", "Status", "Comments"
        ])
        df.to_csv(DATA_FILE, index=False)
    
    # Load data and ensure 'Comments' column exists (for upgrading old files)
    df = pd.read_csv(DATA_FILE)
    if "Comments" not in df.columns:
        df["Comments"] = ""
    return df

def save_data(df):
    df.to_csv(DATA_FILE, index=False)

# --- LOGIN SECTION ---
st.title("🏭 Sugar Factory Permits")

role = st.sidebar.selectbox("Select Role", ["Engineer", "Safety Officer"])
password = st.sidebar.text_input("Password", type="password")

# --- SECURE LOGIN LOGIC ---
if not password:
    st.info("👈 Please enter your password in the sidebar menu to log in.")
    st.stop()
elif role == "Engineer" and password != "eng123":
    st.error("❌ Incorrect password for Engineer role.")
    st.stop()
elif role == "Safety Officer" and password != "safety123":
    st.error("❌ Incorrect password for Safety Officer role.")
    st.stop()
else:
    st.sidebar.success("Logged in successfully!")

# --- 1. ENGINEER SCREEN ---
if role == "Engineer":
    st.header("📝 Create New Permit")
    
    with st.form("permit_form"):
        eng_name = st.text_input("Engineer Name")
        workers = st.text_area("Workers (Comma separated)")
        location = st.selectbox("Location", ["Boiler House", "Mill House", "Centrifugal Section", "Laboratory"])
        
        # UPGRADED: Work Type is now a Dropdown
        work_options = [
            "Routine Maintenance", 
            "Electrical Repair", 
            "Mechanical Repair", 
            "Cleaning / Housekeeping", 
            "Inspection", 
            "Installation / Construction"
        ]
        work_type = st.selectbox("Work Type", work_options)
        
        end_time = st.text_input("End Time (e.g. 18:00)")
        
        st.subheader("Safety Requirements")
        hazards = st.multiselect("Hazards Present", ["Hot Work", "Height Work", "Confined Space", "Chemicals", "Electrical"])
        ppe = st.multiselect("PPE Required", ["Helmet", "Safety Shoes", "Gloves", "Goggles", "Safety Belt", "Ear Plugs"])
        
        submitted = st.form_submit_button("Submit Permit", use_container_width=True)
        
        if submitted:
            if not eng_name or not location:
                st.error("Please fill in at least the Engineer Name and Location.")
            else:
                df = load_data()
                new_id = f"PRMT-{len(df) + 1001}"
                
                new_data = {
                    "Permit ID": new_id,
                    "Date": datetime.now().strftime("%Y-%m-%d"),
                    "Creation Time": datetime.now().strftime("%H:%M:%S"),
                    "Engineer Name": eng_name,
                    "Workers": workers,
                    "Location": location,
                    "Work Type": work_type,
                    "Hazards": ", ".join(hazards),
                    "PPE Required": ", ".join(ppe),
                    "End Time": end_time,
                    "Status": "PENDING",
                    "Comments": "" # Blank comment initially
                }
                
                df = pd.concat([df, pd.DataFrame([new_data])], ignore_index=True)
                save_data(df)
                st.success(f"Permit {new_id} submitted successfully!")

    # Live Status Board for Engineers
    st.divider()
    st.subheader("📊 Recent Permits & Feedback")
    df = load_data()
    if not df.empty:
        # Show the comments column now so engineers see rejection reasons!
        st.dataframe(df[["Permit ID", "Location", "Status", "Comments"]].tail(5), use_container_width=True)

# --- 2. SAFETY OFFICER SCREEN ---
elif role == "Safety Officer":
    st.header("🛡️ Pending Approvals")
    
    df = load_data()
    pending_df = df[df["Status"] == "PENDING"]
    
    if pending_df.empty:
        st.info("🎉 No pending permits! All caught up.")
    else:
        for index, row in pending_df.iterrows():
            with st.expander(f"🚨 {row['Permit ID']} - {row['Location']} ({row['Work Type']})", expanded=True):
                st.markdown(f"**Requested By:** {row['Engineer Name']} at {row['Creation Time']}")
                st.markdown(f"**Workers Involved:** {row['Workers']}")
                st.markdown(f"**Estimated End Time:** {row['End Time']}")
                st.warning(f"**⚠️ Hazards:** {row['Hazards']}")
                st.info(f"**🦺 PPE Required:** {row['PPE Required']}")
                
                # UPGRADED: Suggestion Box
                suggestion = st.text_area("Suggestions / Reason for Rejection", key=f"sugg_{row['Permit ID']}")
                
                # UPGRADED: Side-by-side Approve and Reject buttons
                col1, col2 = st.columns(2)
                
                with col1:
                    if st.button(f"✅ Approve", key=f"app_{row['Permit ID']}", use_container_width=True):
                        df.loc[df["Permit ID"] == row['Permit ID'], "Status"] = "APPROVED"
                        df.loc[df["Permit ID"] == row['Permit ID'], "Comments"] = suggestion
                        save_data(df)
                        st.success(f"Permit {row['Permit ID']} approved!")
                        st.rerun()
                        
                with col2:
                    # Using type="primary" makes the button red/highlighted in Streamlit
                    if st.button(f"❌ Reject", key=f"rej_{row['Permit ID']}", type="primary", use_container_width=True):
                        if not suggestion.strip():
                            st.error("⚠️ You must type a reason in the Suggestions box before rejecting.")
                        else:
                            df.loc[df["Permit ID"] == row['Permit ID'], "Status"] = "REJECTED"
                            df.loc[df["Permit ID"] == row['Permit ID'], "Comments"] = suggestion
                            save_data(df)
                            st.warning(f"Permit {row['Permit ID']} rejected.")
                            st.rerun()

    st.divider()
    st.subheader("📚 Approval History")
    if not df.empty:
        # Puts the newest items at the top of the history list
        st.dataframe(df.iloc[::-1], use_container_width=True)import streamlit as st
import pandas as pd
from datetime import datetime
import os

# --- PAGE SETUP FOR MOBILE ---
st.set_page_config(page_title="Work Permit System", page_icon="🏭", layout="centered")

DATA_FILE = 'permits.csv'

# --- DATABASE SETUP ---
def load_data():
    if not os.path.exists(DATA_FILE):
        df = pd.DataFrame(columns=[
            "Permit ID", "Date", "Creation Time", "Engineer Name", 
            "Workers", "Location", "Work Type", "Hazards", "PPE Required", 
            "End Time", "Status", "Comments"
        ])
        df.to_csv(DATA_FILE, index=False)
    
    # Load data and ensure 'Comments' column exists (for upgrading old files)
    df = pd.read_csv(DATA_FILE)
    if "Comments" not in df.columns:
        df["Comments"] = ""
    return df

def save_data(df):
    df.to_csv(DATA_FILE, index=False)

# --- LOGIN SECTION ---
st.title("🏭 Sugar Factory Permits")

role = st.sidebar.selectbox("Select Role", ["Engineer", "Safety Officer"])
password = st.sidebar.text_input("Password", type="password")

# --- SECURE LOGIN LOGIC ---
if not password:
    st.info("👈 Please enter your password in the sidebar menu to log in.")
    st.stop()
elif role == "Engineer" and password != "eng123":
    st.error("❌ Incorrect password for Engineer role.")
    st.stop()
elif role == "Safety Officer" and password != "safety123":
    st.error("❌ Incorrect password for Safety Officer role.")
    st.stop()
else:
    st.sidebar.success("Logged in successfully!")

# --- 1. ENGINEER SCREEN ---
if role == "Engineer":
    st.header("📝 Create New Permit")
    
    with st.form("permit_form"):
        eng_name = st.text_input("Engineer Name")
        workers = st.text_area("Workers (Comma separated)")
        location = st.selectbox("Location", ["Boiler House", "Mill House", "Centrifugal Section", "Laboratory"])
        
        # UPGRADED: Work Type is now a Dropdown
        work_options = [
            "Routine Maintenance", 
            "Electrical Repair", 
            "Mechanical Repair", 
            "Cleaning / Housekeeping", 
            "Inspection", 
            "Installation / Construction"
        ]
        work_type = st.selectbox("Work Type", work_options)
        
        end_time = st.text_input("End Time (e.g. 18:00)")
        
        st.subheader("Safety Requirements")
        hazards = st.multiselect("Hazards Present", ["Hot Work", "Height Work", "Confined Space", "Chemicals", "Electrical"])
        ppe = st.multiselect("PPE Required", ["Helmet", "Safety Shoes", "Gloves", "Goggles", "Safety Belt", "Ear Plugs"])
        
        submitted = st.form_submit_button("Submit Permit", use_container_width=True)
        
        if submitted:
            if not eng_name or not location:
                st.error("Please fill in at least the Engineer Name and Location.")
            else:
                df = load_data()
                new_id = f"PRMT-{len(df) + 1001}"
                
                new_data = {
                    "Permit ID": new_id,
                    "Date": datetime.now().strftime("%Y-%m-%d"),
                    "Creation Time": datetime.now().strftime("%H:%M:%S"),
                    "Engineer Name": eng_name,
                    "Workers": workers,
                    "Location": location,
                    "Work Type": work_type,
                    "Hazards": ", ".join(hazards),
                    "PPE Required": ", ".join(ppe),
                    "End Time": end_time,
                    "Status": "PENDING",
                    "Comments": "" # Blank comment initially
                }
                
                df = pd.concat([df, pd.DataFrame([new_data])], ignore_index=True)
                save_data(df)
                st.success(f"Permit {new_id} submitted successfully!")

    # Live Status Board for Engineers
    st.divider()
    st.subheader("📊 Recent Permits & Feedback")
    df = load_data()
    if not df.empty:
        # Show the comments column now so engineers see rejection reasons!
        st.dataframe(df[["Permit ID", "Location", "Status", "Comments"]].tail(5), use_container_width=True)

# --- 2. SAFETY OFFICER SCREEN ---
elif role == "Safety Officer":
    st.header("🛡️ Pending Approvals")
    
    df = load_data()
    pending_df = df[df["Status"] == "PENDING"]
    
    if pending_df.empty:
        st.info("🎉 No pending permits! All caught up.")
    else:
        for index, row in pending_df.iterrows():
            with st.expander(f"🚨 {row['Permit ID']} - {row['Location']} ({row['Work Type']})", expanded=True):
                st.markdown(f"**Requested By:** {row['Engineer Name']} at {row['Creation Time']}")
                st.markdown(f"**Workers Involved:** {row['Workers']}")
                st.markdown(f"**Estimated End Time:** {row['End Time']}")
                st.warning(f"**⚠️ Hazards:** {row['Hazards']}")
                st.info(f"**🦺 PPE Required:** {row['PPE Required']}")
                
                # UPGRADED: Suggestion Box
                suggestion = st.text_area("Suggestions / Reason for Rejection", key=f"sugg_{row['Permit ID']}")
                
                # UPGRADED: Side-by-side Approve and Reject buttons
                col1, col2 = st.columns(2)
                
                with col1:
                    if st.button(f"✅ Approve", key=f"app_{row['Permit ID']}", use_container_width=True):
                        df.loc[df["Permit ID"] == row['Permit ID'], "Status"] = "APPROVED"
                        df.loc[df["Permit ID"] == row['Permit ID'], "Comments"] = suggestion
                        save_data(df)
                        st.success(f"Permit {row['Permit ID']} approved!")
                        st.rerun()
                        
                with col2:
                    # Using type="primary" makes the button red/highlighted in Streamlit
                    if st.button(f"❌ Reject", key=f"rej_{row['Permit ID']}", type="primary", use_container_width=True):
                        if not suggestion.strip():
                            st.error("⚠️ You must type a reason in the Suggestions box before rejecting.")
                        else:
                            df.loc[df["Permit ID"] == row['Permit ID'], "Status"] = "REJECTED"
                            df.loc[df["Permit ID"] == row['Permit ID'], "Comments"] = suggestion
                            save_data(df)
                            st.warning(f"Permit {row['Permit ID']} rejected.")
                            st.rerun()

    st.divider()
    st.subheader("📚 Approval History")
    if not df.empty:
        # Puts the newest items at the top of the history list
        st.dataframe(df.iloc[::-1], use_container_width=True)
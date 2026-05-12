import streamlit as st
import pandas as pd
from datetime import datetime

# --- CONFIGURATION ---
st.set_page_config(page_title="Farm Manager Pro", layout="wide")

# 1. Initialize Session States if they don't exist
if 'ledger' not in st.session_state:
    st.session_state.ledger = []
if 'fuel_ledger' not in st.session_state:
    st.session_state.fuel_ledger = []

# --- DATA DEFAULTS ---
DEFAULT_RATES = {
    "Plough": 800, "Cultivator": 700, "Rotivator": 1000, 
    "Trolley": 500, "Blade Work": 900, "Harvester": 2500
}
TRACTOR_ATTACHMENTS = ["Plough", "Cultivator", "Rotivator", "Trolley", "Blade Work"]

st.title("🚜 Digital Farm Ledger")

# --- SECTION 1: ADDING WORK ---
with st.expander("📝 Add New Work Entry", expanded=True):
    col1, col2, col3 = st.columns(3)
    with col1:
        customer_name = st.text_input("Customer Name")
        machine_choice = st.selectbox("Machine", ["Tractor 1", "Tractor 2", "Harvester"])
    with col2:
        if "Tractor" in machine_choice:
            task_choice = st.selectbox("Attachment", TRACTOR_ATTACHMENTS)
        else:
            task_choice = "Harvester"
        rate_label = "₹ per Trip" if task_choice == "Trolley" else "₹ per Hour"
        rate_per_unit = st.number_input(rate_label, value=DEFAULT_RATES.get(task_choice, 0))
    with col3:
        unit_label = "No. of Trips" if task_choice == "Trolley" else "Hours Worked"
        units = st.number_input(unit_label, min_value=0.0, step=0.5 if task_choice != "Trolley" else 1.0)
        payment_init = st.checkbox("Already Paid?")

    if st.button("➕ Save Work Entry", use_container_width=True):
        if customer_name and units > 0:
            total_bill = rate_per_unit * units
            # Add to list
            st.session_state.ledger.append({
                "Customer": customer_name,
                "Work": f"{machine_choice} ({task_choice})",
                "Qty": units,
                "Total (₹)": total_bill,
                "Paid": payment_init
            })
            st.rerun()

# --- SECTION 2: ADDING FUEL ---
with st.expander("⛽ Add Fuel Expense"):
    f_col1, f_col2 = st.columns(2)
    with f_col1:
        f_machine = st.selectbox("Machine", ["Tractor 1", "Tractor 2", "Harvester"], key="f_m")
    with f_col2:
        f_amount = st.number_input("Fuel Amount (₹)", min_value=0, key="f_a")
    if st.button("Save Fuel Charge"):
        if f_amount > 0:
            st.session_state.fuel_ledger.append({"Machine": f_machine, "Amount (₹)": f_amount})
            st.rerun()

st.divider()

# --- SECTION 3: EDITABLE LOGS WITH PERMANENT DELETE ---
log_col1, log_col2 = st.columns([2, 1])

with log_col1:
    st.subheader("📋 Work Log")
    if st.session_state.ledger:
        # Convert to DataFrame for editing
        df_work = pd.DataFrame(st.session_state.ledger)
        
        # KEY FIX: Using num_rows="dynamic" and an explicit Save button
        edited_work = st.data_editor(
            df_work, 
            num_rows="dynamic", 
            use_container_width=True, 
            key="work_editor"
        )
        
        if st.button("🗑️ Confirm Changes/Deletions"):
            # This overwrites the old ledger with whatever is currently in the table
            st.session_state.ledger = edited_work.to_dict('records')
            st.success("Changes Saved!")
            st.rerun()
    else:
        st.info("No work logged.")

with log_col2:
    st.subheader("⛽ Fuel Log")
    if st.session_state.fuel_ledger:
        df_fuel = pd.DataFrame(st.session_state.fuel_ledger)
        edited_fuel = st.data_editor(df_fuel, num_rows="dynamic", use_container_width=True, key="fuel_editor")
        
        if st.button("🗑️ Confirm Fuel Changes"):
            st.session_state.fuel_ledger = edited_fuel.to_dict('records')
            st.success("Fuel Log Updated!")
            st.rerun()
    else:
        st.info("No fuel expenses.")

# --- SECTION 4: NET PROFIT ---
st.divider()
# Re-calculate totals from the current state
total_earned = sum(item['Total (₹)'] for item in st.session_state.ledger)
total_fuel = sum(item['Amount (₹)'] for item in st.session_state.fuel_ledger)
pending_collection = sum(item['Total (₹)'] for item in st.session_state.ledger if not item['Paid'])
net_profit = total_earned - total_fuel

m1, m2, m3 = st.columns(3)
m1.metric("Total Business", f"₹{total_earned:,.2f}")
m2.metric("Fuel Expenses", f"₹{total_fuel:,.2f}")
m3.metric("Net Profit", f"₹{net_profit:,.2f}")

st.subheader(f"💰 Amount still to collect: ₹{pending_collection:,.2f}")
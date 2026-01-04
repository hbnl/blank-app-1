import streamlit as st
import datetime

# --- Page Configuration ---
st.set_page_config(
    page_title="ISP Helpdesk Diagnostic Tool",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Session State Initialization ---
# This ensures that if the page reruns, the diagnostic progress isn't lost
if 'tlos_step' not in st.session_state:
    st.session_state.tlos_step = 1
if 'slow_step' not in st.session_state:
    st.session_state.slow_step = 1
if 'wifi_kb_active' not in st.session_state:
    st.session_state.wifi_kb_active = False
if 'sync_already_verified' not in st.session_state:
    st.session_state.sync_already_verified = False

def reset_workflows():
    st.session_state.tlos_step = 1
    st.session_state.slow_step = 1
    st.session_state.wifi_kb_active = False
    st.session_state.sync_already_verified = False

# --- Sidebar UI ---
with st.sidebar:
    st.title("🛠️ Workflow Selection")
    workflow = st.selectbox(
        "Choose a Diagnostic Path:",
        ["Home", "FTTP TLOS Broadband Troubleshooter", "Slow Speeds Troubleshooter"],
        on_change=reset_workflows
    )

    st.divider()
    st.subheader("📚 Training & Knowledge Base")
    with st.expander("FTTP Architecture Overview"):
        st.write("""
        - **ONT**: Optical Network Terminal (Demarcation point)
        - **SDG**: Smart Digital Gateway (The Router)
        - **Mosaic**: Primary line testing tool
        """)
    with st.expander("WiFi Standards Guide"):
        st.write("""
        - **802.11ax (WiFi 6)**: High capacity
        - **802.11ac (WiFi 5)**: Standard modern speed
        - **802.11n (WiFi 4)**: Legacy, speed bottleneck
        """)
    with st.expander("Red Light Interpretations"):
        st.write("""
        - **LOS Red**: No light received from Exchange
        - **PON Red**: Authentication failure
        - **Power Red**: Internal hardware failure
        """)

# --- Main Application Logic ---

if workflow == "Home":
    st.title("ISP Technical Support Portal")
    st.info("Please select a diagnostic workflow from the sidebar to begin helping the customer.")
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric(label="System Status", value="All Clear")
    with col2:
        st.metric(label="Wait Time", value="< 2 Mins")

# --- WORKFLOW 1: FTTP TLOS ---
elif workflow == "FTTP TLOS Broadband Troubleshooter":
    st.title("🔴 FTTP TLOS Broadband Troubleshooter")
    st.write("Current Step: ", st.session_state.tlos_step)

    if st.session_state.tlos_step == 1:
        st.subheader("Step 1: Initial Power Check")
        st.info("Agent: 'Can I just check that power is going to the ONT? Are you able to check that the plug is correctly inserted?'")
        if st.button("Power is OK"):
            st.session_state.tlos_step = 2
            st.rerun()
        if st.button("Power is NOT OK"):
            st.error("Outcome: Ensure power is connected. If resolved, end call.")
            if st.button("Reset Workflow"): reset_workflows(); st.rerun()

    elif st.session_state.tlos_step == 2:
        st.subheader("Step 2: Device Connectivity Check")
        st.info("Agent: 'Can you confirm that you are experiencing a loss of service across multiple devices (phone, laptop, TV)?'")
        if st.button("Yes - All devices affected"):
            st.session_state.tlos_step = 3
            st.rerun()
        if st.button("No - Single device only"):
            st.warning("Outcome: Refer to 'Device Connectivity' KB article.")
            if st.button("Back"): st.session_state.tlos_step = 1; st.rerun()

    elif st.session_state.tlos_step == 3:
        st.subheader("Step 3: Mosaic One Care & Physical Check")
        st.warning("Action: Navigate to Mosaic One Care and run line test.")
        st.info("Agent: 'Please check the cables. Green head on the far left of the ONT, and Ethernet next to it connected to the Router WAN port.'")
        
        cables = st.radio("Cabling confirmed correct?", ["Pending", "Yes", "No"])
        ont_red = st.radio("Is the ONT Optical light RED?", ["Pending", "Yes", "No"])

        if cables == "Yes" and ont_red == "No":
            if st.button("Proceed to RAG Status"):
                st.session_state.tlos_step = 4
                st.rerun()
        elif ont_red == "Yes":
            st.error("Outcome: RED Light detected. Check green fibre cable. If persists, follow Service Visit escalation.")
            if st.button("Reset"): reset_workflows(); st.rerun()

    elif st.session_state.tlos_step == 4:
        st.subheader("Step 4: Mosaic RAG Status")
        circuit = st.radio("Is 'Circuit' Status GREEN?", ["Pending", "Yes", "No"])
        router = st.radio("Is 'Router' Status GREEN?", ["Pending", "Yes", "No"])

        if circuit == "Yes" and router == "Yes":
            st.success("Outcome: Connection appears working. Refer to 'Device Connectivity' KB.")
            if st.button("Reset"): reset_workflows(); st.rerun()
        elif circuit == "No" or router == "No":
            if st.button("Proceed to Reboot Step"):
                st.session_state.tlos_step = 5
                st.rerun()

    elif st.session_state.tlos_step == 5:
        st.subheader("Step 5: Reboot Equipment")
        st.info("Agent: 'Please power off both the ONT and the router. Wait 15 seconds, then turn them back on.'")
        if st.button("Reboot Completed"):
            st.session_state.tlos_step = 6
            st.rerun()

    elif st.session_state.tlos_step == 6:
        st.subheader("Step 6: Final Online Check")
        final = st.radio("After 2 minutes, is the circuit now ONLINE?", ["Pending", "Yes", "No"])
        if final == "Yes":
            st.success("Outcome: Service restored by reboot.")
        elif final == "No":
            st.error("Outcome: Still offline. Follow 'Service Visit' escalation process.")
        if st.button("Finish"): reset_workflows(); st.rerun()

# --- WORKFLOW 2: SLOW SPEEDS ---
elif workflow == "Slow Speeds Troubleshooter":
    st.title("🐢 Slow Speeds Troubleshooter")

    # This workflow branches into a "WiFi Diagnostic" sub-workflow
    if not st.session_state.wifi_kb_active:
        
        if st.session_state.slow_step == 1:
            st.subheader("Step 1: GDPR Check")
            if st.button("GDPR Passed"):
                st.session_state.slow_step = 2
                st.rerun()
            if st.button("GDPR Failed"):
                st.error("Outcome: Authenticate account holder before proceeding.")

        elif st.session_state.slow_step == 2:
            st.subheader("Step 2: M1 Line Test")
            st.info("Action: Run line test in M1/Mosaic.")
            if st.button("Test Initiated"):
                st.session_state.slow_step = 3
                st.rerun()

        elif st.session_state.slow_step == 3:
            st.subheader("Step 3: Fault Isolation")
            st.info("Agent: 'Are the slow speeds being measured directly at the router via Ethernet?'")
            if st.button("No - WiFi/Device Issue"):
                st.session_state.wifi_kb_active = True
                st.session_state.sync_already_verified = False
                st.rerun()
            if st.button("Yes - Isolated to Router"):
                st.session_state.slow_step = 4
                st.rerun()

        elif st.session_state.slow_step == 4:
            st.subheader("Step 4 & 5: Physical & ONT Check")
            ont_rag = st.radio("Is ONT OK (No Red Lights)?", ["Pending", "Yes", "No"])
            cables = st.radio("Are cables undamaged?", ["Pending", "Yes", "No"])
            if ont_rag == "No" or cables == "No":
                st.error("Outcome: Physical fault detected. Raise Repair Ticket.")
            elif ont_rag == "Yes" and cables == "Yes":
                if st.button("Proceed to Step 6"):
                    st.session_state.slow_step = 6
                    st.rerun()

        elif st.session_state.slow_step == 6:
            st.subheader("Step 7 & 8: M1 Results")
            m1_green = st.radio("Are 'Circuit' and 'Router' GREEN?", ["Pending", "Yes", "No"])
            speed_rag = st.radio("Is Speed Test Result GREEN (within 15%)?", ["Pending", "Yes", "No"])
            
            if m1_green == "No":
                st.error("Outcome: Router/Circuit fault. Raise Repair Ticket.")
            elif speed_rag == "Yes":
                st.success("Outcome: Speeds to router are optimal.")
                if st.button("Start WiFi Diagnosis"):
                    st.session_state.wifi_kb_active = True
                    st.session_state.sync_already_verified = True
                    st.rerun()
            elif speed_rag == "No":
                if st.button("Check Provisioning (Step 9)"):
                    st.session_state.slow_step = 9
                    st.rerun()

        elif st.session_state.slow_step == 9:
            st.subheader("Step 9 & 10: Provisioning & Trends")
            provision = st.radio("Do 'Plan' and 'Speed Profile' match?", ["Pending", "Yes", "No"])
            trend = st.radio("Are trends consistent?", ["Pending", "Yes", "No"])
            
            if provision == "No":
                st.error("Outcome: Mismatch. Raise escalation to NetOps.")
            elif trend == "No":
                st.error("Outcome: Network maintenance required.")
            else:
                st.warning("Demarcation point ok. Transitioning to WiFi investigation.")
                if st.button("Start WiFi Diagnosis"):
                    st.session_state.wifi_kb_active = True
                    st.session_state.sync_already_verified = True
                    st.rerun()

    # --- Integrated WiFi KB Workflow ---
    else:
        st.title("📱 KB: Slow Speeds - End User Devices")
        
        if not st.session_state.sync_already_verified:
            st.subheader("Verification")
            sync = st.radio("Is FTTP Sync Speed in Mosaic within range?", ["Pending", "Yes", "No"])
            if sync == "No":
                st.error("Outcome: RAISE LINE FAULT. Speed below guarantee.")
                if st.button("Reset"): reset_workflows(); st.rerun()
                st.stop()
            elif sync == "Yes":
                if st.button("Continue WiFi Deep Dive"):
                    st.session_state.sync_already_verified = True
                    st.rerun()
                st.stop()

        # Gather WiFi Data
        rssi = st.number_input("Enter Signal Strength (RSSI) e.g. -60", value=-50, min_value=-100, max_value=-20)
        band = st.radio("Connected to 5GHz?", ["Yes", "No"])
        standard = st.selectbox("WiFi Standard", ["ax (WiFi 6)", "ac (WiFi 5)", "n", "g"])
        devices = st.number_input("Number of connected devices", value=5)

        if st.button("Generate Recommendation"):
            st.divider()
            st.subheader("Results")
            
            # Diagnostic Logic
            recom = "Unknown"
            script = "Checking telemetry..."

            if rssi <= -67:
                recom = "MESH EXTENDER REQUIRED / REPOSITION"
                script = "Signal weak due to distance or obstacles. Recommend Mesh system."
            elif band == "No":
                recom = "SPLIT BANDS / HARDWARE LIMITATION"
                script = "Device is on 2.4GHz. Split bands to force 5GHz if supported."
            elif devices > 20:
                recom = "HIGH CONGESTION"
                script = "Too many devices. Advise Ethernet for stationary devices."
            elif "n" in standard or "g" in standard:
                recom = "LEGACY DEVICE BOTTLENECK"
                script = "Hardware bottleneck detected on this device standard."
            else:
                recom = "OPTIMAL - CHECK DEVICE SOFTWARE"
                script = "WiFi performance is optimal. Check for VPNs or software updates."

            st.code(f"""
DIAGNOSTIC DATE: {datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}
SYNC STATUS:    VERIFIED OK
DEVICE RSSI:    {rssi} dBm
WIFI STANDARD:  {standard.upper()}
OUTCOME:        {recom}
            """, language="markdown")
            
            st.info(f"**Agent Script:** \"{script}\"")
            
        if st.button("Restart Diagnostic"): 
            reset_workflows()
            st.rerun()
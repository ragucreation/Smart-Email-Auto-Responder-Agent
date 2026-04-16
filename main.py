import streamlit as st
import database
import orchestrator
import gmail_service
import json
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="AI Smart Inbox", page_icon="📧", layout="wide")

# Premium CSS for Glassmorphism & Modern UI
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600&display=swap');
    
    * { font-family: 'Outfit', sans-serif; }
    
    .stApp {
        background: radial-gradient(circle at top left, #1e1e2f, #121212);
        color: #e0e0e0;
    }
    
    .main-card {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        padding: 25px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        margin-bottom: 20px;
    }
    
    .inbox-item {
        padding: 15px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.05);
        cursor: pointer;
        transition: all 0.3s ease;
    }
    
    .inbox-item:hover {
        background: rgba(255, 255, 255, 0.1);
        transform: scale(1.02);
        border-radius: 10px;
    }
    
    .priority-high { color: #ff4b2b; font-weight: bold; }
    .priority-medium { color: #ffb75e; }
    .priority-low { color: #56ab2f; }
    
    .tag {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.8rem;
        margin-right: 5px;
    }
    
    .tag-urgent { background: #ff4b2b22; border: 1px solid #ff4b2b; color: #ff4b2b; }
    .tag-business { background: #00d2ff22; border: 1px solid #00d2ff; color: #00d2ff; }
    .tag-general { background: #9d50bb22; border: 1px solid #9d50bb; color: #9d50bb; }
    
    /* Animation */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .animate-fade-in { animation: fadeIn 0.5s ease forwards; }
</style>
""", unsafe_allow_html=True)

# --- State Management ---
if 'selected_email' not in st.session_state:
    st.session_state.selected_email = None

# --- Header ---
col_head1, col_head2 = st.columns([4, 1])
with col_head1:
    st.title("📧 AI Executive Agent")
    st.caption("Intelligent Inbox Management & Auto-Response System")
with col_head2:
    if st.button("🔄 Sync Inbox", use_container_width=True):
        with st.spinner("Syncing Gmail..."):
            orchestrator.sync_inbox()
            st.rerun()

# --- Load Data ---
emails = database.get_emails_with_analysis()

# --- Sidebar Filters ---
with st.sidebar:
    st.header("🔍 Filters")
    category_filter = st.multiselect("Category", ["Urgent", "Business Opportunity", "General", "Follow-up"], default=["Urgent", "Business Opportunity", "General", "Follow-up"])
    urgency_filter = st.radio("Urgency", ["All", "High", "Medium", "Low"])
    
    st.divider()
    st.info("💡 **Pro-tip**: Approval for 'Business Opportunities' will include lead metadata in the response context.")

# Filter logic
filtered_emails = [e for e in emails if (e['category'] in category_filter or not category_filter)]
if urgency_filter != "All":
    filtered_emails = [e for e in filtered_emails if e['urgency'] == urgency_filter]

# --- Layout ---
col_list, col_detail = st.columns([1, 1.5])

# Inbox List
with col_list:
    st.subheader("📥 Inbox")
    if not filtered_emails:
        st.write("No emails found for selected filters.")
    else:
        for idx, email in enumerate(filtered_emails):
            with st.container():
                # Item box
                tag_class = "tag-general"
                if email['category'] == "Urgent": tag_class = "tag-urgent"
                if email['category'] == "Business Opportunity": tag_class = "tag-business"
                
                urgency_color = "white"
                if email['urgency'] == "High": urgency_color = "#ff4b2b"
                if email['urgency'] == "Medium": urgency_color = "#ffb75e"
                
                # Manual click handle
                if st.button(f"**{email['sender'][:30]}...**\n\n{email['subject'][:40]}...", key=f"btn_{email['id']}", use_container_width=True):
                    st.session_state.selected_email = email
                
                st.markdown(f"""
                <div style="font-size: 0.8rem; margin-top: -10px; margin-bottom: 10px;">
                    <span class="tag {tag_class}">{email['category']}</span>
                    <span style="color: {urgency_color}">● {email['urgency']}</span>
                    <span style="float: right; color: #888;">{email['received_at'][:10]}</span>
                </div>
                <hr style="opacity: 0.1">
                """, unsafe_allow_html=True)

# Email Detail View
with col_detail:
    if st.session_state.selected_email:
        email = st.session_state.selected_email
        st.markdown(f'<div class="main-card animate-fade-in">', unsafe_allow_html=True)
        
        st.subheader(email['subject'])
        st.text(f"From: {email['sender']}")
        st.divider()
        
        # AI Insights Tab
        it1, it2 = st.tabs(["📄 Message", "🧠 AI Insights"])
        
        with it1:
            st.markdown(email['body'])
            
        with it2:
            ic1, ic2, ic3 = st.columns(3)
            ic1.metric("Intent", email['intent'].capitalize())
            ic2.metric("Sentiment", email['sentiment'].capitalize())
            ic3.metric("Priority", f"{email['priority_score']}/100")
            
            if email['category'] == "Business Opportunity":
                st.write("💼 **Lead Metadata Detected:**")
                lead_data = json.loads(email['lead_data'] or "{}")
                if lead_data:
                    st.json(lead_data)
                else:
                    st.write("*No structured lead data extracted.*")

        st.divider()
        
        # Reply Section
        st.subheader("✍️ Suggested Reply")
        reply_status = email['reply_status']
        
        if reply_status == 'sent':
            st.success("✅ Reply already sent.")
            st.code(email['suggested_reply'])
        else:
            suggested_reply = st.text_area("AI Draft", value=email['suggested_reply'], height=250)
            
            sc1, sc2, sc3 = st.columns([1,1,1])
            if sc1.button("✅ Approve & Send", use_container_width=True):
                with st.spinner("Sending reply..."):
                    # Actual send logic
                    try:
                        service = gmail_service.get_gmail_service()
                        # Extract email from sender string "Name <email@xxx.com>"
                        import re
                        match = re.search(r'<(.*)>', email['sender'])
                        to_addr = match.group(1) if match else email['sender']
                        
                        gmail_service.send_reply(service, email['thread_id'], to_addr, email['subject'], suggested_reply)
                        database.update_reply_status(email['id'], 'sent')
                        st.success("Reply sent successfully!")
                        st.session_state.selected_email['reply_status'] = 'sent'
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error sending reply: {e}")
            
            if sc2.button("✨ Regenerate", use_container_width=True):
                with st.spinner("Regenerating..."):
                    from ai_engine import analyze_email
                    new_analysis = analyze_email(email['sender'], email['subject'], email['body'])
                    database.save_analysis(email['id'], new_analysis)
                    st.rerun()
            
            if sc3.button("📝 Edit Manually", use_container_width=True):
                st.info("You can edit the text in the box above.")
        
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.info("Select an email from the list to view details and AI insights.")

# --- Initialization ---
if __name__ == "__main__":
    database.init_db()

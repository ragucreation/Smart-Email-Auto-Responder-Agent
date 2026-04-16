import database
import gmail_service
import ai_engine
import time

def sync_inbox():
    """
    Fetches new emails from Gmail, saves them to DB, and triggers AI analysis.
    """
    database.init_db()
    
    try:
        service = gmail_service.get_gmail_service()
    except Exception as e:
        print(f"Sync error (Gmail Service): {e}")
        return
        
    messages = gmail_service.list_messages(service, max_results=20)
    
    for msg_meta in messages:
        msg_id = msg_meta['id']
        
        # Check if already processed
        # For simplicity, we process if not in DB
        # A more robust system would check for updates
        
        # Get existing details
        existing_emails = [e['id'] for e in database.get_emails_with_analysis()]
        if msg_id in existing_emails:
            continue
            
        print(f"Processing new message: {msg_id}")
        details = gmail_service.get_message_details(service, msg_id)
        if details:
            # Save email
            database.save_email(details)
            
            # Run AI Analysis
            analysis = ai_engine.analyze_email(
                sender=details['sender'],
                subject=details['subject'],
                body=details['body']
            )
            
            # Save Analysis
            database.save_analysis(msg_id, analysis)
            print(f"Analysis complete for: {details['subject']}")

if __name__ == "__main__":
    sync_inbox()

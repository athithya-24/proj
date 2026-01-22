def send_email_confirmation(name, email, booking_details):
    # In a real app, use smtplib or SendGrid here
    # For assignment, we print to console/log
    print(f"--- EMAIL SENT TO {email} ---")
    print(f"Dear {name}, your booking for {booking_details} is confirmed.")
    return True
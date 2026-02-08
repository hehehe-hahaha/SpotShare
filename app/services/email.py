"""Email notification service."""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from app.config.settings import get_settings

settings = get_settings()


def send_email(
    to_email: str,
    subject: str,
    body_html: str,
    body_text: Optional[str] = None,
):
    """
    Send an email notification.

    If EMAIL_ENABLED is False, emails are logged instead of sent (useful for demo/dev).
    """
    if not settings.EMAIL_ENABLED:
        # Demo mode: just log the email
        print(f"\n{'='*60}")
        print(f"📧 EMAIL (Demo Mode - Not Actually Sent)")
        print(f"{'='*60}")
        print(f"To: {to_email}")
        print(f"Subject: {subject}")
        print(f"\n{body_html if body_html else body_text}")
        print(f"{'='*60}\n")
        return

    # Production mode: actually send email
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = settings.EMAIL_FROM
        msg['To'] = to_email

        # Add text and HTML parts
        if body_text:
            part1 = MIMEText(body_text, 'plain')
            msg.attach(part1)

        if body_html:
            part2 = MIMEText(body_html, 'html')
            msg.attach(part2)

        # Send via SMTP
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            if settings.SMTP_USER and settings.SMTP_PASSWORD:
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)

        print(f"✅ Email sent to {to_email}: {subject}")

    except Exception as e:
        print(f"❌ Failed to send email to {to_email}: {e}")


def send_booking_confirmation_to_buyer(
    buyer_email: str,
    buyer_name: str,
    event_name: str,
    event_date: str,
    listing_address: str,
    leaser_name: str,
    price: float,
    walking_distance: Optional[float] = None,
):
    """Send booking confirmation email to buyer."""
    subject = f"Booking Confirmed: {event_name}"

    distance_text = f"{walking_distance} mi walk" if walking_distance else "nearby"

    body_html = f"""
    <html>
      <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; background: linear-gradient(135deg, #FFF7ED 0%, #FFF1F2 100%); padding: 20px;">
        <div style="max-width: 600px; margin: 0 auto; background-color: white; border-radius: 16px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
          
          <!-- Header -->
          <div style="background: linear-gradient(135deg, #EF4444 0%, #F97316 100%); padding: 30px 20px; text-align: center;">
            <h1 style="color: white; margin: 0; font-size: 28px;">🎵 SpotShare</h1>
            <p style="color: white; margin: 10px 0 0 0; font-size: 14px; opacity: 0.9;">Your Festival Parking Solution</p>
          </div>

          <!-- Content -->
          <div style="padding: 30px 20px;">
            <h2 style="color: #EF4444; margin-top: 0;">🎉 Parking Confirmed!</h2>
            <p style="font-size: 16px;">Hi <strong>{buyer_name}</strong>,</p>
            <p style="font-size: 16px;">Great news! Your parking spot for <strong style="color: #EF4444;">{event_name}</strong> is confirmed and ready for you!</p>

            <div style="background: linear-gradient(135deg, #FFF7ED 0%, #FED7AA 100%); padding: 20px; border-radius: 12px; margin: 25px 0; border: 2px solid #F97316;">
              <h3 style="margin-top: 0; color: #EA580C; font-size: 18px;">🎫 Your Booking Details</h3>
              <table style="width: 100%; border-collapse: collapse;">
                <tr>
                  <td style="padding: 8px 0; color: #666; font-size: 14px;">🎪 Event:</td>
                  <td style="padding: 8px 0; font-weight: bold; text-align: right;">{event_name}</td>
                </tr>
                <tr>
                  <td style="padding: 8px 0; color: #666; font-size: 14px;">📅 Date:</td>
                  <td style="padding: 8px 0; font-weight: bold; text-align: right;">{event_date}</td>
                </tr>
                <tr>
                  <td style="padding: 8px 0; color: #666; font-size: 14px;">📍 Parking at:</td>
                  <td style="padding: 8px 0; font-weight: bold; text-align: right;">{listing_address}</td>
                </tr>
                <tr>
                  <td style="padding: 8px 0; color: #666; font-size: 14px;">🚶 Walking:</td>
                  <td style="padding: 8px 0; font-weight: bold; text-align: right; color: #16A34A;">{distance_text}</td>
                </tr>
                <tr>
                  <td style="padding: 8px 0; color: #666; font-size: 14px;">👤 Spot Owner:</td>
                  <td style="padding: 8px 0; font-weight: bold; text-align: right;">{leaser_name}</td>
                </tr>
                <tr style="border-top: 2px solid #F97316;">
                  <td style="padding: 12px 0; color: #EA580C; font-size: 16px; font-weight: bold;">💰 Total:</td>
                  <td style="padding: 12px 0; font-size: 20px; font-weight: bold; text-align: right; color: #EF4444;">${price}</td>
                </tr>
              </table>
            </div>

            <div style="background-color: #FEF3C7; border-left: 4px solid #F59E0B; padding: 15px; border-radius: 8px; margin: 20px 0;">
              <p style="margin: 0; font-size: 14px; color: #92400E;">
                <strong>🎸 Pro Tip:</strong> Arrive early to secure your spot and enjoy a stress-free festival experience!
              </p>
            </div>

            <p style="font-size: 16px; margin-top: 25px;">Have an amazing time at the festival! 🎉</p>
            <p style="font-size: 16px; margin: 5px 0;">Rock on! 🎸</p>
          </div>

          <!-- Footer -->
          <div style="background-color: #F9FAFB; padding: 20px; text-align: center; border-top: 1px solid #E5E7EB;">
            <p style="margin: 0; font-size: 12px; color: #6B7280;">
              This is an automated email from SpotShare. Please do not reply.
            </p>
            <p style="margin: 10px 0 0 0; font-size: 12px; color: #9CA3AF;">
              🎵 SpotShare - Your Festival Parking Solution in Austin, TX
            </p>
          </div>
        </div>
      </body>
    </html>
    """

    send_email(buyer_email, subject, body_html)


def send_booking_notification_to_leaser(
    leaser_email: str,
    leaser_name: str,
    buyer_name: str,
    event_name: str,
    event_date: str,
    listing_address: str,
    price: float,
):
    """Send booking notification email to leaser."""
    subject = f"New Booking: {event_name}"

    body_html = f"""
    <html>
      <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; background: linear-gradient(135deg, #ECFDF5 0%, #FEF3C7 100%); padding: 20px;">
        <div style="max-width: 600px; margin: 0 auto; background-color: white; border-radius: 16px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
          
          <!-- Header -->
          <div style="background: linear-gradient(135deg, #10B981 0%, #F59E0B 100%); padding: 30px 20px; text-align: center;">
            <h1 style="color: white; margin: 0; font-size: 28px;">🎵 SpotShare</h1>
            <p style="color: white; margin: 10px 0 0 0; font-size: 14px; opacity: 0.9;">Your Festival Parking Solution</p>
          </div>

          <!-- Content -->
          <div style="padding: 30px 20px;">
            <h2 style="color: #10B981; margin-top: 0;">💰 Ka-Ching! New Booking!</h2>
            <p style="font-size: 16px;">Hi <strong>{leaser_name}</strong>,</p>
            <p style="font-size: 16px;">Awesome news! Someone just booked your parking spot for <strong style="color: #10B981;">{event_name}</strong>!</p>

            <div style="background: linear-gradient(135deg, #ECFDF5 0%, #D1FAE5 100%); padding: 20px; border-radius: 12px; margin: 25px 0; border: 2px solid #10B981;">
              <h3 style="margin-top: 0; color: #047857; font-size: 18px;">🎫 Booking Details</h3>
              <table style="width: 100%; border-collapse: collapse;">
                <tr>
                  <td style="padding: 8px 0; color: #666; font-size: 14px;">👤 Festival Goer:</td>
                  <td style="padding: 8px 0; font-weight: bold; text-align: right;">{buyer_name}</td>
                </tr>
                <tr>
                  <td style="padding: 8px 0; color: #666; font-size: 14px;">🎪 Event:</td>
                  <td style="padding: 8px 0; font-weight: bold; text-align: right;">{event_name}</td>
                </tr>
                <tr>
                  <td style="padding: 8px 0; color: #666; font-size: 14px;">📅 Date:</td>
                  <td style="padding: 8px 0; font-weight: bold; text-align: right;">{event_date}</td>
                </tr>
                <tr>
                  <td style="padding: 8px 0; color: #666; font-size: 14px;">📍 Your Spot:</td>
                  <td style="padding: 8px 0; font-weight: bold; text-align: right;">{listing_address}</td>
                </tr>
                <tr style="border-top: 2px solid #10B981;">
                  <td style="padding: 12px 0; color: #047857; font-size: 16px; font-weight: bold;">💵 You Earned:</td>
                  <td style="padding: 12px 0; font-size: 20px; font-weight: bold; text-align: right; color: #10B981;">${price}</td>
                </tr>
              </table>
            </div>

            <div style="background-color: #FEF3C7; border-left: 4px solid #F59E0B; padding: 15px; border-radius: 8px; margin: 20px 0;">
              <p style="margin: 0; font-size: 14px; color: #92400E;">
                <strong>📝 Important:</strong> Please ensure your parking spot is clean, accessible, and available for {buyer_name} on the event date.
              </p>
            </div>

            <p style="font-size: 16px; margin-top: 25px;">Thanks for being an awesome spot owner! 🏠</p>
            <p style="font-size: 16px; margin: 5px 0;">Keep rocking! 🎸</p>
          </div>

          <!-- Footer -->
          <div style="background-color: #F9FAFB; padding: 20px; text-align: center; border-top: 1px solid #E5E7EB;">
            <p style="margin: 0; font-size: 12px; color: #6B7280;">
              This is an automated email from SpotShare. Please do not reply.
            </p>
            <p style="margin: 10px 0 0 0; font-size: 12px; color: #9CA3AF;">
              🎵 SpotShare - Your Festival Parking Solution in Austin, TX
            </p>
          </div>
        </div>
      </body>
    </html>
    """

    send_email(leaser_email, subject, body_html)


def send_event_notification_to_leaser(
    leaser_email: str,
    leaser_name: str,
    event_name: str,
    event_date: str,
    event_venue: str,
    listing_address: str,
    distance_to_event: float,
):
    """Send event notification email to leaser about nearby event."""
    subject = f"Upcoming Event Near You: {event_name}"

    body_html = f"""
    <html>
      <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
        <div style="max-width: 600px; margin: 0 auto; padding: 20px; background-color: #f9f9f9; border-radius: 8px;">
          <h2 style="color: #F59E0B;">📅 Nearby Event Opportunity</h2>
          <p>Hi {leaser_name},</p>
          <p>There's an upcoming event near your parking spot! This could be a great opportunity to earn extra income.</p>

          <div style="background-color: white; padding: 15px; border-radius: 6px; margin: 20px 0;">
            <h3 style="margin-top: 0; color: #F59E0B;">Event Details</h3>
            <p><strong>Event:</strong> {event_name}</p>
            <p><strong>Date:</strong> {event_date}</p>
            <p><strong>Venue:</strong> {event_venue}</p>
            <p><strong>Your Parking Spot:</strong> {listing_address}</p>
            <p><strong>Distance:</strong> {distance_to_event} mi from event</p>
          </div>

          <p>Log in to SpotShare to accept this event and make your parking spot available to buyers.</p>

          <div style="text-align: center; margin: 30px 0;">
            <a href="{settings.FRONTEND_URL}/dashboard"
               style="background-color: #4F46E5; color: white; padding: 12px 30px; text-decoration: none; border-radius: 6px; display: inline-block;">
              View in Dashboard
            </a>
          </div>

          <p style="margin-top: 30px; font-size: 12px; color: #666;">
            This is an automated email from SpotShare. Please do not reply to this email.
          </p>
        </div>
      </body>
    </html>
    """

    send_email(leaser_email, subject, body_html)

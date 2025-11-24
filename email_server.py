#!/usr/bin/env python3
"""
Free Python Email Server for Order Notifications
Sends emails to sales team when orders are placed
Sends emails to customers when order status changes

Run: python3 email_server.py
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import smtplib
import ssl
import socket
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import os

app = Flask(__name__)

# CORS Configuration - Allow requests from your domain
# Hostinger: Update these to match your production domain
ALLOWED_ORIGINS = os.environ.get('ALLOWED_ORIGINS', '').split(',') if os.environ.get('ALLOWED_ORIGINS') else [
    'http://localhost:8080',
    'http://localhost:5173',
    'https://ziavitutuicoffeecompany.com',
    'https://www.ziavitutuicoffeecompany.com'
]
CORS(app, origins=ALLOWED_ORIGINS)  # Allow React app to call this API

# ============================================
# EMAIL CONFIGURATION
# ============================================
# Get from environment variables (set in hPanel Python App settings)
# Fallback to hardcoded values for local development
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 465
EMAIL_ADDRESS = os.environ.get('EMAIL_ADDRESS', 'freddarlington98@gmail.com')
EMAIL_PASSWORD = os.environ.get('EMAIL_PASSWORD', 'fypq feuz izew jrxi')  # Remove spaces automatically
SALES_TEAM_EMAIL = os.environ.get('SALES_TEAM_EMAIL', 'freddarlington98@gmail.com')  # Where to send new order notifications

# ============================================
# HELPER FUNCTIONS
# ============================================
def send_email_smtp(to_email, subject, html_body, from_name=None):
    """Send email using SMTP SSL with improved error handling
    
    Args:
        to_email: Recipient email address
        subject: Email subject
        html_body: HTML email body
        from_name: Optional display name for sender (e.g., "Ziavitutui Coffee Company Sales Team")
    """
    password = EMAIL_PASSWORD.replace(' ', '')
    
    msg = MIMEMultipart('alternative')
    msg['Subject'] = subject
    # Set From field with display name if provided
    if from_name:
        msg['From'] = f"{from_name} <{EMAIL_ADDRESS}>"
    else:
        msg['From'] = EMAIL_ADDRESS
    msg['To'] = to_email
    
    html_part = MIMEText(html_body, 'html')
    msg.attach(html_part)
    
    # Verify DNS resolution first
    try:
        ip_address = socket.gethostbyname(SMTP_SERVER)
        print(f"✅ DNS resolved: {SMTP_SERVER} -> {ip_address}")
    except socket.gaierror as dns_error:
        error_msg = f"DNS resolution failed for {SMTP_SERVER}: {str(dns_error)}"
        print(f"❌ {error_msg}")
        return False, error_msg
    
    # Try SSL first (port 465)
    try:
        print(f"Attempting SSL connection to {SMTP_SERVER}:{SMTP_PORT}...")
        context = ssl.create_default_context()
        server = smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, context=context, timeout=30)
        print(f"✅ Connected, authenticating...")
        server.login(EMAIL_ADDRESS, password)
        print(f"✅ Authenticated, sending email...")
        server.send_message(msg)
        server.quit()
        print(f"✅ Email sent successfully via SSL to {to_email}")
        return True, None
    except socket.gaierror as dns_error:
        error_msg = f"DNS error during connection: {str(dns_error)}"
        print(f"❌ {error_msg}")
        return False, error_msg
    except Exception as ssl_error:
        print(f"⚠️ SSL connection failed: {str(ssl_error)}")
        # Try TLS as fallback (port 587)
        try:
            print(f"Trying TLS connection on port 587...")
            server = smtplib.SMTP(SMTP_SERVER, 587, timeout=30)
            server.starttls(context=ssl.create_default_context())
            server.login(EMAIL_ADDRESS, password)
            server.send_message(msg)
            server.quit()
            print(f"✅ Email sent successfully via TLS to {to_email}")
            return True, None
        except Exception as tls_error:
            error_msg = f"Both SSL and TLS failed. SSL: {str(ssl_error)}. TLS: {str(tls_error)}"
            print(f"❌ {error_msg}")
            return False, error_msg

def create_customer_confirmation_email_html(order_data):
    """Create beautiful HTML email for customer order confirmation"""
    order_items = '\n'.join([
        f"• {item['name']} - {item['variant']} (Qty: {item['quantity']}) - {item['price']}"
        for item in order_data['items']
    ])
    
    order_date = datetime.now().strftime('%d %B %Y at %I:%M %p')
    
    html = f"""<!DOCTYPE html>
<html>
<head>
    <style>
        body {{
            font-family: Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f4f4f4;
        }}
        .container {{
            background-color: #ffffff;
            border-radius: 8px;
            padding: 30px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .header {{
            background: linear-gradient(135deg, #8B4513 0%, #A0522D 100%);
            color: white;
            padding: 20px;
            border-radius: 8px 8px 0 0;
            margin: -30px -30px 20px -30px;
            text-align: center;
        }}
        .success-badge {{
            display: inline-block;
            background-color: #28a745;
            color: white;
            padding: 8px 16px;
            border-radius: 20px;
            font-weight: bold;
            margin: 10px 0;
        }}
        .message-box {{
            background-color: #f0f7ff;
            border-left: 4px solid #8B4513;
            padding: 15px;
            margin: 20px 0;
            border-radius: 5px;
        }}
        .order-details {{
            background-color: #fafafa;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
        }}
        .order-items {{
            background-color: #fff;
            padding: 15px;
            border-radius: 5px;
            border: 1px solid #e0e0e0;
            white-space: pre-line;
            font-family: 'Courier New', monospace;
            line-height: 1.8;
            margin: 10px 0;
        }}
        .total-box {{
            background: linear-gradient(135deg, #8B4513 0%, #A0522D 100%);
            color: white;
            padding: 20px;
            border-radius: 5px;
            text-align: center;
            margin: 20px 0;
            font-size: 24px;
            font-weight: bold;
        }}
        .footer {{
            text-align: center;
            margin-top: 30px;
            padding-top: 20px;
            border-top: 2px solid #e0e0e0;
            color: #666;
            font-size: 14px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>☕ Order Confirmation</h1>
        </div>
        
        <div style="text-align: center;">
            <span class="success-badge">ORDER RECEIVED</span>
        </div>
        
        <p>Hello {order_data['customer_name']},</p>
        
        <div class="message-box">
            <p style="margin: 0; font-size: 16px;"><strong>Thank you for your order! We've received it and will start processing it soon. Our team will contact you shortly to confirm payment and arrange delivery.</strong></p>
        </div>
        
        <div class="order-details">
            <p><strong>Order ID:</strong> #{order_data['order_id']}</p>
            <p><strong>Order Date:</strong> {order_date}</p>
            <p><strong>Status:</strong> <span style="color: #8B4513; font-weight: bold;">New Order</span></p>
        </div>
        
        <div>
            <h3 style="color: #8B4513; margin-bottom: 10px;">Order Items:</h3>
            <div class="order-items">{order_items}</div>
        </div>
        
        <div class="total-box">
            Total Amount: {order_data['total_amount']}
        </div>
        
        <div class="footer">
            <p>We'll keep you updated on your order status. If you have any questions, please don't hesitate to contact us.</p>
            <p style="margin-top: 15px;">
                <strong>Ziavitutui Coffee Company</strong><br>
                Premium Coffee from Ghana's Volta Region
            </p>
        </div>
    </div>
</body>
</html>"""
    return html

def create_sales_team_email_html(order_data):
    """Create beautiful HTML email for sales team"""
    order_items = '\n'.join([
        f"• {item['name']} - {item['variant']} (Qty: {item['quantity']}) - {item['price']}"
        for item in order_data['items']
    ])
    
    order_date = datetime.now().strftime('%d %B %Y at %I:%M %p')
    
    html = f"""<!DOCTYPE html>
<html>
<head>
    <style>
        body {{
            font-family: Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f4f4f4;
        }}
        .container {{
            background-color: #ffffff;
            border-radius: 8px;
            padding: 30px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .header {{
            background: linear-gradient(135deg, #8B4513 0%, #A0522D 100%);
            color: white;
            padding: 20px;
            border-radius: 8px 8px 0 0;
            margin: -30px -30px 20px -30px;
            text-align: center;
        }}
        .alert-badge {{
            display: inline-block;
            background-color: #ff6b6b;
            color: white;
            padding: 8px 16px;
            border-radius: 20px;
            font-weight: bold;
            margin: 10px 0;
            font-size: 18px;
        }}
        .info-box {{
            background-color: #f0f7ff;
            border-left: 4px solid #8B4513;
            padding: 15px;
            margin: 20px 0;
            border-radius: 5px;
        }}
        .customer-details {{
            background-color: #fafafa;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
        }}
        .order-items {{
            background-color: #fff;
            padding: 15px;
            border-radius: 5px;
            border: 1px solid #e0e0e0;
            white-space: pre-line;
            font-family: 'Courier New', monospace;
            line-height: 1.8;
            margin: 10px 0;
        }}
        .total-box {{
            background: linear-gradient(135deg, #8B4513 0%, #A0522D 100%);
            color: white;
            padding: 20px;
            border-radius: 5px;
            text-align: center;
            margin: 20px 0;
            font-size: 24px;
            font-weight: bold;
        }}
        .footer {{
            text-align: center;
            margin-top: 30px;
            padding-top: 20px;
            border-top: 2px solid #e0e0e0;
            color: #666;
            font-size: 14px;
        }}
        .action-button {{
            display: inline-block;
            background-color: #8B4513;
            color: white;
            padding: 12px 24px;
            text-decoration: none;
            border-radius: 5px;
            margin-top: 10px;
            font-weight: bold;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🛒 New Order Received!</h1>
        </div>
        
        <div style="text-align: center;">
            <span class="alert-badge">NEW ORDER</span>
        </div>
        
        <div class="info-box">
            <p style="margin: 0; font-size: 16px;"><strong>Order ID: #{order_data['order_id']}</strong></p>
            <p style="margin: 5px 0 0 0;">Order Date: {order_date}</p>
        </div>
        
        <div class="customer-details">
            <h3 style="color: #8B4513; margin-top: 0;">Customer Information:</h3>
            <p><strong>Name:</strong> {order_data['customer_name']}</p>
            <p><strong>Email:</strong> {order_data['customer_email']}</p>
            <p><strong>Phone:</strong> {order_data.get('customer_phone', 'Not provided')}</p>
            <p><strong>Address:</strong> {order_data.get('customer_address', 'Not provided')}</p>
        </div>
        
        <div>
            <h3 style="color: #8B4513; margin-bottom: 10px;">Order Items:</h3>
            <div class="order-items">{order_items}</div>
        </div>
        
        <div class="total-box">
            Total Amount: {order_data['total_amount']}
        </div>
        
        {f'<div class="info-box"><p><strong>Customer Notes:</strong><br>{order_data.get("customer_notes", "No special notes")}</p></div>' if order_data.get('customer_notes') and order_data.get('customer_notes') != 'No special notes' else ''}
        
        <div class="footer">
            <p>Please process this order and update the status in the Orders dashboard.</p>
            <a href="http://localhost:8080/orders" class="action-button">View Orders Dashboard</a>
        </div>
    </div>
</body>
</html>"""
    return html

# ============================================
# API ENDPOINTS
# ============================================
@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'message': 'Email server is running'})

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint for monitoring"""
    return jsonify({
        'status': 'healthy',
        'service': 'Ziavitutui Coffee Email Server',
        'version': '1.0.0'
    })

@app.route('/send-order-notification', methods=['POST'])
def send_order_notification():
    """Send email notifications to both sales team and customer when new order is placed"""
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ['order_id', 'customer_name', 'customer_email', 'items', 'total_amount']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        results = {
            'sales_team_email': {'sent': False, 'error': None},
            'customer_email': {'sent': False, 'error': None}
        }
        
        # Send email to sales team
        try:
            sales_html = create_sales_team_email_html(data)
            sales_subject = f"New Order Received - #{data['order_id']} - Ziavitutui Coffee"
            success, error = send_email_smtp(SALES_TEAM_EMAIL, sales_subject, sales_html, "Ziavitutui Coffee Company Sales Team")
            results['sales_team_email'] = {'sent': success, 'error': error}
            if success:
                print(f"✅ Sales team email sent to {SALES_TEAM_EMAIL}")
            else:
                print(f"❌ Sales team email failed: {error}")
        except Exception as e:
            results['sales_team_email'] = {'sent': False, 'error': str(e)}
            print(f"❌ Sales team email error: {str(e)}")
        
        # Send confirmation email to customer
        try:
            customer_html = create_customer_confirmation_email_html(data)
            customer_subject = f"Order Confirmation - #{data['order_id']} - Ziavitutui Coffee"
            success, error = send_email_smtp(data['customer_email'], customer_subject, customer_html, "Ziavitutui Coffee Company Sales Team")
            results['customer_email'] = {'sent': success, 'error': error}
            if success:
                print(f"✅ Customer confirmation email sent to {data['customer_email']}")
            else:
                print(f"❌ Customer email failed: {error}")
        except Exception as e:
            results['customer_email'] = {'sent': False, 'error': str(e)}
            print(f"❌ Customer email error: {str(e)}")
        
        # Return success if at least one email was sent
        if results['sales_team_email']['sent'] or results['customer_email']['sent']:
            return jsonify({
                'success': True,
                'message': 'Order notifications processed',
                'results': results
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to send both emails',
                'results': results
            }), 500
            
    except Exception as e:
        print(f"❌ Server error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def create_contact_confirmation_email_html(contact_data):
    """Create beautiful HTML email for customer contact confirmation"""
    contact_date = datetime.now().strftime('%d %B %Y at %I:%M %p')
    
    html = f"""<!DOCTYPE html>
<html>
<head>
    <style>
        body {{
            font-family: Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f4f4f4;
        }}
        .container {{
            background-color: #ffffff;
            border-radius: 8px;
            padding: 30px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .header {{
            background: linear-gradient(135deg, #8B4513 0%, #A0522D 100%);
            color: white;
            padding: 20px;
            border-radius: 8px 8px 0 0;
            margin: -30px -30px 20px -30px;
            text-align: center;
        }}
        .success-badge {{
            display: inline-block;
            background-color: #28a745;
            color: white;
            padding: 8px 16px;
            border-radius: 20px;
            font-weight: bold;
            margin: 10px 0;
        }}
        .message-box {{
            background-color: #f0f7ff;
            border-left: 4px solid #8B4513;
            padding: 15px;
            margin: 20px 0;
            border-radius: 5px;
        }}
        .footer {{
            text-align: center;
            margin-top: 30px;
            padding-top: 20px;
            border-top: 2px solid #e0e0e0;
            color: #666;
            font-size: 14px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>☕ Message Received</h1>
        </div>
        
        <div style="text-align: center;">
            <span class="success-badge">THANK YOU</span>
        </div>
        
        <p>Hello {contact_data['name']},</p>
        
        <div class="message-box">
            <p style="margin: 0; font-size: 16px;"><strong>Thank you for contacting Ziavitutui Coffee Company! We've received your message and will get back to you as soon as possible.</strong></p>
        </div>
        
        <div style="background-color: #fafafa; padding: 15px; border-radius: 5px; margin: 20px 0;">
            <p><strong>Your Message:</strong></p>
            <p style="white-space: pre-line; background-color: #fff; padding: 15px; border-radius: 5px; border: 1px solid #e0e0e0;">{contact_data['message']}</p>
        </div>
        
        <div style="background-color: #fafafa; padding: 15px; border-radius: 5px; margin: 20px 0;">
            <p><strong>Inquiry Type:</strong> {contact_data.get('inquiry_type', 'General Inquiry').title()}</p>
            <p><strong>Submitted:</strong> {contact_date}</p>
        </div>
        
        <div class="footer">
            <p>We typically respond within 24 hours. If your inquiry is urgent, please call us at:</p>
            <p style="margin-top: 10px;">
                <strong>Phone:</strong> +233 244 649 810 / +233 262 822 978<br>
                <strong>Email:</strong> ziavitutuicoffeecompany@gmail.com
            </p>
            <p style="margin-top: 15px;">
                <strong>Ziavitutui Coffee Company</strong><br>
                Premium Coffee from Ghana's Volta Region
            </p>
        </div>
    </div>
</body>
</html>"""
    return html

def create_contact_admin_email_html(contact_data):
    """Create beautiful HTML email for admin contact notification"""
    contact_date = datetime.now().strftime('%d %B %Y at %I:%M %p')
    
    html = f"""<!DOCTYPE html>
<html>
<head>
    <style>
        body {{
            font-family: Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f4f4f4;
        }}
        .container {{
            background-color: #ffffff;
            border-radius: 8px;
            padding: 30px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .header {{
            background: linear-gradient(135deg, #8B4513 0%, #A0522D 100%);
            color: white;
            padding: 20px;
            border-radius: 8px 8px 0 0;
            margin: -30px -30px 20px -30px;
            text-align: center;
        }}
        .alert-badge {{
            display: inline-block;
            background-color: #ff6b6b;
            color: white;
            padding: 8px 16px;
            border-radius: 20px;
            font-weight: bold;
            margin: 10px 0;
            font-size: 18px;
        }}
        .info-box {{
            background-color: #f0f7ff;
            border-left: 4px solid #8B4513;
            padding: 15px;
            margin: 20px 0;
            border-radius: 5px;
        }}
        .customer-details {{
            background-color: #fafafa;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
        }}
        .message-box {{
            background-color: #fff;
            padding: 15px;
            border-radius: 5px;
            border: 1px solid #e0e0e0;
            white-space: pre-line;
            margin: 10px 0;
        }}
        .footer {{
            text-align: center;
            margin-top: 30px;
            padding-top: 20px;
            border-top: 2px solid #e0e0e0;
            color: #666;
            font-size: 14px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📧 New Contact Form Submission</h1>
        </div>
        
        <div style="text-align: center;">
            <span class="alert-badge">NEW MESSAGE</span>
        </div>
        
        <div class="info-box">
            <p style="margin: 0; font-size: 16px;"><strong>Inquiry Type:</strong> {contact_data.get('inquiry_type', 'General Inquiry').title()}</p>
            <p style="margin: 5px 0 0 0;"><strong>Received:</strong> {contact_date}</p>
        </div>
        
        <div class="customer-details">
            <h3 style="color: #8B4513; margin-top: 0;">Contact Information:</h3>
            <p><strong>Name:</strong> {contact_data['name']}</p>
            <p><strong>Email:</strong> {contact_data['email']}</p>
            {f"<p><strong>Phone:</strong> {contact_data['phone']}</p>" if contact_data.get('phone') else ""}
            {f"<p><strong>Company:</strong> {contact_data['company']}</p>" if contact_data.get('company') else ""}
            <p><strong>Newsletter Subscription:</strong> {'Yes' if contact_data.get('newsletter') else 'No'}</p>
        </div>
        
        <div>
            <h3 style="color: #8B4513; margin-bottom: 10px;">Message:</h3>
            <div class="message-box">{contact_data['message']}</div>
        </div>
        
        <div class="footer">
            <p>Please respond to this inquiry as soon as possible.</p>
            <p style="margin-top: 10px;">
                <strong>Reply to:</strong> {contact_data['email']}<br>
                {f"<strong>Phone:</strong> {contact_data['phone']}<br>" if contact_data.get('phone') else ""}
            </p>
        </div>
    </div>
</body>
</html>"""
    return html

@app.route('/send-contact-message', methods=['POST'])
def send_contact_message():
    """Send contact form emails to both customer and admin"""
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ['name', 'email', 'message']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        results = {
            'customer_email': {'sent': False, 'error': None},
            'admin_email': {'sent': False, 'error': None}
        }
        
        # Send confirmation email to customer
        try:
            customer_html = create_contact_confirmation_email_html(data)
            customer_subject = f"Thank You for Contacting Ziavitutui Coffee"
            success, error = send_email_smtp(data['email'], customer_subject, customer_html, "Ziavitutui Coffee Company Customer Service Team")
            results['customer_email'] = {'sent': success, 'error': error}
            if success:
                print(f"✅ Customer confirmation email sent to {data['email']}")
            else:
                print(f"❌ Customer email failed: {error}")
        except Exception as e:
            results['customer_email'] = {'sent': False, 'error': str(e)}
            print(f"❌ Customer email error: {str(e)}")
        
        # Send notification email to admin
        try:
            admin_html = create_contact_admin_email_html(data)
            admin_subject = f"New Contact Form: {data.get('inquiry_type', 'General Inquiry').title()} - {data['name']}"
            success, error = send_email_smtp(SALES_TEAM_EMAIL, admin_subject, admin_html, "Ziavitutui Coffee Company Customer Service Team")
            results['admin_email'] = {'sent': success, 'error': error}
            if success:
                print(f"✅ Admin notification email sent to {SALES_TEAM_EMAIL}")
            else:
                print(f"❌ Admin email failed: {error}")
        except Exception as e:
            results['admin_email'] = {'sent': False, 'error': str(e)}
            print(f"❌ Admin email error: {str(e)}")
        
        # Return success if at least one email was sent
        if results['customer_email']['sent'] or results['admin_email']['sent']:
            return jsonify({
                'success': True,
                'message': 'Contact message processed',
                'results': results
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to send both emails',
                'results': results
            }), 500
            
    except Exception as e:
        print(f"❌ Server error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def create_newsletter_confirmation_email_html(email):
    """Create HTML email for newsletter subscription confirmation"""
    html = f"""<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px; background-color: #f4f4f4; }}
        .container {{ background-color: #ffffff; border-radius: 8px; padding: 30px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        .header {{ background: linear-gradient(135deg, #8B4513 0%, #A0522D 100%); color: white; padding: 20px; border-radius: 8px 8px 0 0; margin: -30px -30px 20px -30px; text-align: center; }}
        .success-badge {{ display: inline-block; background-color: #4CAF50; color: white; padding: 8px 16px; border-radius: 20px; font-weight: bold; margin: 10px 0; font-size: 18px; }}
        .info-box {{ background-color: #f0f7ff; border-left: 4px solid #8B4513; padding: 15px; margin: 20px 0; border-radius: 5px; }}
        .footer {{ text-align: center; margin-top: 30px; padding-top: 20px; border-top: 2px solid #e0e0e0; color: #666; font-size: 14px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>☕ Welcome to Ziavitutui Coffee Newsletter!</h1>
        </div>
        
        <div style="text-align: center;">
            <span class="success-badge">SUBSCRIBED</span>
        </div>
        
        <p>Hello,</p>
        
        <div class="info-box">
            <p style="margin: 0; font-size: 16px;"><strong>Thank you for subscribing to our newsletter!</strong></p>
        </div>
        
        <p>We're excited to have you join our community of coffee lovers. You'll now receive:</p>
        <ul>
            <li>Exclusive offers and discounts</li>
            <li>New product announcements</li>
            <li>Updates about our sustainability initiatives</li>
            <li>Stories from our coffee farms in the Volta Region</li>
        </ul>
        
        <p>We promise to only send you valuable content and never spam your inbox.</p>
        
        <div class="footer">
            <p><strong>Ziavitutui Coffee Company</strong><br>Premium Coffee from Ghana's Volta Region</p>
            <p style="margin-top: 10px; font-size: 12px;">You can unsubscribe at any time by replying to this email.</p>
        </div>
    </div>
</body>
</html>"""
    return html

def create_newsletter_admin_email_html(email):
    """Create HTML email for admin newsletter subscription notification"""
    html = f"""<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px; background-color: #f4f4f4; }}
        .container {{ background-color: #ffffff; border-radius: 8px; padding: 30px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        .header {{ background: linear-gradient(135deg, #8B4513 0%, #A0522D 100%); color: white; padding: 20px; border-radius: 8px 8px 0 0; margin: -30px -30px 20px -30px; text-align: center; }}
        .alert-badge {{ display: inline-block; background-color: #4CAF50; color: white; padding: 8px 16px; border-radius: 20px; font-weight: bold; margin: 10px 0; font-size: 18px; }}
        .info-box {{ background-color: #f0f7ff; border-left: 4px solid #8B4513; padding: 15px; margin: 20px 0; border-radius: 5px; }}
        .footer {{ text-align: center; margin-top: 30px; padding-top: 20px; border-top: 2px solid #e0e0e0; color: #666; font-size: 14px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📬 New Newsletter Subscription</h1>
        </div>
        
        <div style="text-align: center;">
            <span class="alert-badge">NEW SUBSCRIBER</span>
        </div>
        
        <div class="info-box">
            <p style="margin: 0; font-size: 16px;">A new subscriber has joined your newsletter!</p>
        </div>
        
        <p><strong>Email Address:</strong> {email}</p>
        <p><strong>Subscription Date:</strong> {datetime.now().strftime('%d %B %Y at %I:%M %p')}</p>
        
        <div class="footer">
            <p><strong>Ziavitutui Coffee Company</strong></p>
        </div>
    </div>
</body>
</html>"""
    return html

@app.route('/subscribe-newsletter', methods=['POST'])
def subscribe_newsletter():
    """Handle newsletter subscription - send confirmation to user and notification to admin"""
    try:
        data = request.json
        
        # Validate required fields
        if 'email' not in data:
            return jsonify({
                'success': False,
                'error': 'Missing required field: email'
            }), 400
        
        email = data['email'].strip()
        
        # Basic email validation
        if not email or '@' not in email:
            return jsonify({
                'success': False,
                'error': 'Invalid email address'
            }), 400
        
        results = {
            'customer_email': {'sent': False, 'error': None},
            'admin_email': {'sent': False, 'error': None}
        }
        
        # Send confirmation email to subscriber
        try:
            customer_html = create_newsletter_confirmation_email_html(email)
            customer_subject = "Welcome to Ziavitutui Coffee Newsletter!"
            success, error = send_email_smtp(email, customer_subject, customer_html, "Ziavitutui Coffee Company Customer Service Team")
            results['customer_email'] = {'sent': success, 'error': error}
            if success:
                print(f"✅ Newsletter confirmation email sent to {email}")
            else:
                print(f"❌ Newsletter confirmation email failed: {error}")
        except Exception as e:
            results['customer_email'] = {'sent': False, 'error': str(e)}
            print(f"❌ Newsletter confirmation email error: {str(e)}")
        
        # Send notification email to admin
        try:
            admin_html = create_newsletter_admin_email_html(email)
            admin_subject = f"New Newsletter Subscription: {email}"
            success, error = send_email_smtp(SALES_TEAM_EMAIL, admin_subject, admin_html, "Ziavitutui Coffee Company Customer Service Team")
            results['admin_email'] = {'sent': success, 'error': error}
            if success:
                print(f"✅ Newsletter admin notification sent to {SALES_TEAM_EMAIL}")
            else:
                print(f"❌ Newsletter admin notification failed: {error}")
        except Exception as e:
            results['admin_email'] = {'sent': False, 'error': str(e)}
            print(f"❌ Newsletter admin notification error: {str(e)}")
        
        # Return success if at least customer email was sent
        if results['customer_email']['sent']:
            return jsonify({
                'success': True,
                'message': 'Newsletter subscription successful',
                'results': results
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to send confirmation email',
                'results': results
            }), 500
            
    except Exception as e:
        print(f"❌ Server error in /subscribe-newsletter: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def create_status_update_email_html(status_data):
    """Create beautiful HTML email for order status updates"""
    order_items = '\n'.join([
        f"• {item['name']} - {item['variant']} (Qty: {item['quantity']}) - {item['price']}"
        for item in status_data['items']
    ])
    
    # Status-specific styling and icons
    status_config = {
        'processing': {
            'badge_color': '#ff9800',
            'badge_text': 'PROCESSING',
            'icon': '⚙️',
            'title': 'Order Being Processed'
        },
        'shipped': {
            'badge_color': '#2196F3',
            'badge_text': 'SHIPPED',
            'icon': '🚚',
            'title': 'Order Shipped!'
        },
        'completed': {
            'badge_color': '#28a745',
            'badge_text': 'COMPLETED',
            'icon': '✅',
            'title': 'Order Completed'
        },
        'cancelled': {
            'badge_color': '#dc3545',
            'badge_text': 'CANCELLED',
            'icon': '❌',
            'title': 'Order Update'
        },
        'new': {
            'badge_color': '#17a2b8',
            'badge_text': 'NEW',
            'icon': '📦',
            'title': 'Order Confirmation'
        }
    }
    
    config = status_config.get(status_data['order_status'].lower(), status_config['new'])
    
    html = f"""<!DOCTYPE html>
<html>
<head>
    <style>
        body {{
            font-family: Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f4f4f4;
        }}
        .container {{
            background-color: #ffffff;
            border-radius: 8px;
            padding: 30px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .header {{
            background: linear-gradient(135deg, #8B4513 0%, #A0522D 100%);
            color: white;
            padding: 20px;
            border-radius: 8px 8px 0 0;
            margin: -30px -30px 20px -30px;
            text-align: center;
        }}
        .status-badge {{
            display: inline-block;
            background-color: {config['badge_color']};
            color: white;
            padding: 8px 16px;
            border-radius: 20px;
            font-weight: bold;
            margin: 10px 0;
            font-size: 18px;
        }}
        .message-box {{
            background-color: #f0f7ff;
            border-left: 4px solid #8B4513;
            padding: 15px;
            margin: 20px 0;
            border-radius: 5px;
        }}
        .order-details {{
            background-color: #fafafa;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
        }}
        .order-items {{
            background-color: #fff;
            padding: 15px;
            border-radius: 5px;
            border: 1px solid #e0e0e0;
            white-space: pre-line;
            font-family: 'Courier New', monospace;
            line-height: 1.8;
            margin: 10px 0;
        }}
        .total-box {{
            background: linear-gradient(135deg, #8B4513 0%, #A0522D 100%);
            color: white;
            padding: 20px;
            border-radius: 5px;
            text-align: center;
            margin: 20px 0;
            font-size: 24px;
            font-weight: bold;
        }}
        .footer {{
            text-align: center;
            margin-top: 30px;
            padding-top: 20px;
            border-top: 2px solid #e0e0e0;
            color: #666;
            font-size: 14px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{config['icon']} {config['title']}</h1>
        </div>
        
        <div style="text-align: center;">
            <span class="status-badge">{config['badge_text']}</span>
        </div>
        
        <p>Hello {status_data['customer_name']},</p>
        
        <div class="message-box">
            <p style="margin: 0; font-size: 16px;"><strong>{status_data['status_message']}</strong></p>
        </div>
        
        <div class="order-details">
            <p><strong>Order ID:</strong> #{status_data['order_id']}</p>
            <p><strong>Order Date:</strong> {status_data['order_date']}</p>
            <p><strong>Status:</strong> <span style="color: {config['badge_color']}; font-weight: bold;">{status_data['order_status']}</span></p>
        </div>
        
        <div>
            <h3 style="color: #8B4513; margin-bottom: 10px;">Order Items:</h3>
            <div class="order-items">{order_items}</div>
        </div>
        
        <div class="total-box">
            Total Amount: {status_data['total_amount']}
        </div>
        
        <div class="footer">
            <p>Track your order anytime at: <a href="https://www.ziavitutui.com/track-order" style="color: #8B4513;">www.ziavitutui.com/track-order</a></p>
            <p style="margin-top: 15px;">
                <strong>Ziavitutui Coffee Company</strong><br>
                Premium Coffee from Ghana's Volta Region
            </p>
        </div>
    </div>
</body>
</html>"""
    return html

@app.route('/send-status-update', methods=['POST'])
def send_status_update():
    """Send email to customer when order status changes"""
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ['to_email', 'customer_name', 'order_id', 'order_status', 'status_message', 'items', 'total_amount', 'order_date']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Create status update email
        status_html = create_status_update_email_html(data)
        subject = f"Order #{data['order_id']} - {data['order_status']}"
        
        # Send email to customer
        success, error = send_email_smtp(data['to_email'], subject, status_html, "Ziavitutui Coffee Company Sales Team")
        
        if success:
            print(f"✅ Status update email sent to {data['to_email']} for order #{data['order_id']}")
            return jsonify({
                'success': True,
                'message': 'Status update email sent successfully'
            })
        else:
            print(f"❌ Status update email failed: {error}")
            return jsonify({
                'success': False,
                'error': f'Failed to send email: {error}'
            }), 500
        
    except Exception as e:
        print(f"❌ Server error in /send-status-update: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================
# RUN SERVER
# ============================================
if __name__ == '__main__':
    print("=" * 60)
    print("Ziavitutui Coffee - Email Notification Server")
    print("=" * 60)
    print(f"📧 Email: {EMAIL_ADDRESS}")
    print(f"📬 Sales Team: {SALES_TEAM_EMAIL}")
    print(f"🔒 CORS Origins: {', '.join(ALLOWED_ORIGINS)}")
    print("=" * 60)
    print()
    print("API Endpoints:")
    print("  GET  /health - Health check")
    print("  POST /send-order-notification - Send new order email to sales team")
    print("  POST /send-contact-message - Send contact form emails (customer + admin)")
    print("  POST /subscribe-newsletter - Subscribe to newsletter (customer + admin)")
    print("  POST /send-status-update - Send status update to customer")
    print()
    
    # Get port from environment (Hostinger Python App assigns this automatically)
    # Fallback to 5001 for local development
    port = int(os.environ.get('PORT', 5001))
    host = os.environ.get('HOST', '0.0.0.0')
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'
    
    print(f"🌐 Server starting on {host}:{port}")
    print(f"🐛 Debug mode: {debug}")
    print("=" * 60)
    print()
    print("Press Ctrl+C to stop the server")
    print()
    
    app.run(host=host, port=port, debug=debug)


from datetime import datetime


def create_order_sms(order_id, customer_name, total_amount):
    """Create a demo order confirmation SMS."""

    message = (
        f"Hi {customer_name}, your TamilCart order "
        f"#{order_id} has been confirmed. "
        f"Order amount: Rs.{total_amount}. "
        "Thank you for shopping with us!"
    )

    return message


def send_demo_sms(phone_number, message):
    """Simulate SMS sending. No real SMS is sent."""

    masked_number = (
        phone_number[-4:].rjust(len(phone_number), "*")
        if phone_number
        else "Not provided"
    )

    print("\n========== DEMO SMS ==========")
    print("Time:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("To:", masked_number)
    print("Message:", message)
    print("Status: DEMO ONLY - Not actually sent")
    print("==============================\n")

    return {
        "success": True,
        "status": "demo_only",
        "message": message
    }
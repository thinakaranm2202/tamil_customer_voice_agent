from services.order_service import create_order
from services.sms_service import create_order_sms, send_demo_sms


def place_order(customer_name, phone_number, product_name, total_amount):

    # Step 1: Save order in database
    order = create_order(
        customer_name,
        phone_number,
        product_name,
        total_amount
    )

    if not order["success"]:
        return {
            "success": False,
            "message": "Order creation failed"
        }

    # Step 2: Create SMS message
    sms_message = create_order_sms(
        order["order_id"],
        customer_name,
        total_amount
    )

    # Step 3: Send demo SMS
    sms_result = send_demo_sms(
        phone_number,
        sms_message
    )

    return {
        "success": True,
        "order": order,
        "sms": sms_result
    }
import re

from services.order_notification import place_order


PRODUCTS = {
    "charger": {
        "name": "USB-C Fast Charger",
        "price": 499,
        "keywords": ["charger", "charge", "usb"]
    },
    "mouse": {
        "name": "Wireless Mouse",
        "price": 699,
        "keywords": ["mouse"]
    },
    "speaker": {
        "name": "Bluetooth Speaker",
        "price": 1299,
        "keywords": ["speaker"]
    },
    "bottle": {
        "name": "Stainless Steel Bottle",
        "price": 399,
        "keywords": ["bottle"]
    }
}


class VoiceOrderFlow:

    def __init__(self):
        self.state = "idle"
        self.product = None
        self.quantity = 1

    def reset(self):
        self.state = "idle"
        self.product = None
        self.quantity = 1

    def handle(self, message):

        text = message.lower().strip()

        # Start order
        if self.state == "idle":

            order_words = [
                "order", "buy", "purchase",
                "vaanganum", "vaanganu",
                "order pannanum", "book"
            ]

            if not any(word in text for word in order_words):
                return None

            self.state = "product"

            return (
                "Sure! Which product would you like "
                "to order? We have charger, mouse, "
                "speaker and bottle."
            )

        # Select product
        if self.state == "product":

            selected = None

            for key, item in PRODUCTS.items():

                if any(word in text for word in item["keywords"]):
                    selected = item
                    break

            if not selected:
                return (
                    "Sorry, please choose charger, "
                    "mouse, speaker or bottle."
                )

            self.product = selected
            self.state = "quantity"

            return (
                f"{selected['name']} costs "
                f"Rs.{selected['price']}. "
                "How many would you like?"
            )

        # Select quantity
        if self.state == "quantity":

            match = re.search(r"\b(\d+)\b", text)

            if not match:
                return "Please tell me the quantity in numbers."

            quantity = int(match.group(1))

            if quantity < 1 or quantity > 10:
                return "For this demo, please choose between 1 and 10."

            self.quantity = quantity

            total = self.product["price"] * quantity

            self.state = "confirmation"

            return (
                f"Your order is {quantity} "
                f"{self.product['name']}. "
                f"Total amount is Rs.{total}. "
                "Shall I confirm this demo order?"
            )

        # Confirm order
        if self.state == "confirmation":

            positive = [
                "yes", "confirm", "confirmed",
                "correct", "ok", "okay",
                "aama", "sari", "pannunga"
            ]

            negative = [
                "no", "cancel", "vendam",
                "illa", "stop"
            ]

            if any(word in text.split() for word in positive):

                total = self.product["price"] * self.quantity

                result = place_order(
                    customer_name="Demo Customer",
                    phone_number="0000000000",
                    product_name=self.product["name"],
                    total_amount=total
                )

                order_id = result["order"]["order_id"]

                self.reset()

                return (
                    f"Your demo order is confirmed. "
                    f"Your order ID is {order_id}. "
                    "This is a demo confirmation. "
                    "No real SMS has been sent."
                )

            if any(word in text.split() for word in negative):

                self.reset()

                return "No problem. Your demo order was cancelled."

            return (
                "Would you like me to confirm "
                "or cancel this demo order?"
            )

        return None
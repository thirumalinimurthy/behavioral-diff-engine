
def calculate_discount(price):
    return price * 0.10


def calculate_final_price(price):
    discount = calculate_discount(price)
    return price - discount

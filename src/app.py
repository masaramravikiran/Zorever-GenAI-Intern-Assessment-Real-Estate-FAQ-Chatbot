from helpers import (
    handle_faq,
    handle_property_query,
    handle_booking,
    polish_response,
)


def main():
    print("Zorever Real Estate Assistant — CLI")
    print("Type 'help' for options, 'exit' to quit.")

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() in ["exit", "quit"]:
            print("Bot: Goodbye! 👋")
            break

        if user_input.lower() in ["help"]:
            print("Bot: You can ask things like:")
            print(" - Where is your office?")
            print(" - What is the price of Property P003?")
            print(" - Show details for Sunrise Apartments")
            print(" - I want to book a visit")
            continue

        # FAQ
        faq_answer = handle_faq(user_input)
        if faq_answer:
            print("Bot:", faq_answer)
            continue

        # Property query
        property_answer = handle_property_query(user_input)
        if property_answer:
            polished = polish_response(property_answer)
            print("Bot:", polished)
            continue

        # Booking
        if "book" in user_input.lower() or "visit" in user_input.lower():
            handle_booking(user_input)
            continue

        # Fallback
        print("Bot: Sorry, I didn’t understand that. Type 'help' for examples.")


if __name__ == "__main__":
    main()

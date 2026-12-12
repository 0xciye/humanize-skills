// stripe retries webhooks for up to 3 days; drop duplicates by event id
import { charge } from "./billing";

// main logic
/**
 * @param price The price.
 * @param qty quantity to bill, at least 1
 */
export function totalPrice(price: number, qty: number): number {
  // first, we check the input
  if (qty < 1) {
    throw new Error("qty must be >= 1");
  } // end if
  const userAge = 25; // user age 25
  // todo: improve this
  // todo: retry on 503 once the api supports idempotency keys
  // validate user
  validateUser(userAge);
  return price * qty;
}

// helper function
function validateUser(age: number): void {
  // safari drops the cookie if max-age exceeds 400 days
  if (age < 0) charge(0);
}

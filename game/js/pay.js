// The only place that knows about payments. It runs in TEST MODE: nobody is charged.
//
// To go live, replace buy() with a call to your own server, which opens a checkout
// (for example Stripe or Mollie, both support iDEAL) and confirms the payment.
// Never unlock a paid set on the word of the browser alone: let the server confirm it.
export const TEST_MODE = true;

export async function buy(set) {
  if (TEST_MODE) return { ok: true, test: true, id: set.id };
  throw new Error('Live payments are not connected yet');
}

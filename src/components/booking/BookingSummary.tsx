"use client";

import type { BookingStatus, BookingSummaryData } from "@/types/booking";
import { stadiumStands } from "@/data/stadiumSections";

type BookingSummaryProps = {
  summary: BookingSummaryData;
  status: BookingStatus;
  onContinue: () => void;
  onBack: () => void;
};

const money = (amount: number) => new Intl.NumberFormat("en-GB", { style: "currency", currency: "GBP" }).format(amount);

export default function BookingSummary({ summary, status, onContinue, onBack }: BookingSummaryProps) {
  const firstSeat = summary.seats[0];
  const stand = stadiumStands.find((item) => item.id === firstSeat?.standId);
  const section = stand?.sections.find((item) => item.id === firstSeat?.sectionId);

  if (status === "confirmed") {
    return <section className="booking-card booking-confirmation" aria-live="polite">
      <div className="booking-confirmation-icon" aria-hidden="true">✓</div>
      <span className="booking-kicker">SAMPLE BOOKING CONFIRMED</span>
      <h2>You’re ready for matchday.</h2>
      <p>Your sample booking for <strong>{summary.match.name}</strong> is confirmed in this prototype.</p>
      <div className="booking-confirmation-ticket"><span>{stand?.name} · {section?.name}</span><strong>Row {firstSeat?.rowNumber} · Seat {summary.seats.map((seat) => seat.seatNumber).join(", ")}</strong><b>{money(summary.totalPrice)}</b></div>
      <p className="booking-prototype-note">This is a frontend demonstration. No payment was taken and no seats were reserved.</p>
      <button className="booking-secondary-button" type="button" onClick={onBack}>Return to seat selection</button>
    </section>;
  }

  return <section className="booking-card" aria-labelledby="booking-summary-title">
    <div className="booking-card-heading"><div><span className="booking-kicker">YOUR BOOKING</span><h2 id="booking-summary-title">Review your seats</h2></div><span className="booking-step">STEP 1 OF 2</span></div>
    <div className="booking-match"><span>MATCH</span><strong>{summary.match.name}</strong><small>{summary.match.date} · {summary.match.stadiumName}</small></div>
    <div className="booking-seat-heading"><span>SEAT DETAILS</span><span>PRICE</span></div>
    {summary.seats.map((seat) => <div className="booking-seat-row" key={seat.id}>
      <div><strong>{stadiumStands.find((item) => item.id === seat.standId)?.name} · {stadiumStands.find((item) => item.id === seat.standId)?.sections.find((item) => item.id === seat.sectionId)?.name}</strong><small>Row {seat.rowNumber} · Seat {seat.seatNumber}</small></div>
      <b>{money(seat.price)}</b>
    </div>)}
    <div className="booking-total"><span>Total</span><strong>{money(summary.totalPrice)}</strong></div>
    <p className="booking-prototype-note">Sample checkout only. No payment or reservation will be made.</p>
    <div className="booking-actions"><button className="booking-secondary-button" type="button" onClick={onBack}>Back to seats</button><button className="booking-primary-button" type="button" onClick={onContinue}>Continue to Checkout <span aria-hidden="true">→</span></button></div>
  </section>;
}

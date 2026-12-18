"use client";

import { useMemo, useState } from "react";
import { sampleSeats } from "@/data/seats";
import { useStadiumStore } from "@/stores/useStadiumStore";
import type { BookingStatus, BookingSummaryData } from "@/types/booking";
import BookingSummary from "@/components/booking/BookingSummary";
import SeatSelectionPanel from "@/components/stadium/SeatSelectionPanel";

const sampleMatch = { id: "sx-demo", name: "Northbridge FC vs Riverside United", date: "Saturday, 18 July · 15:00", stadiumName: "The StadiumX Football Ground" };

export default function BookingFlow() {
  const selectedSeatId = useStadiumStore((state) => state.selectedSeatId);
  const [showSummary, setShowSummary] = useState(false);
  const [status, setStatus] = useState<BookingStatus>("review");
  const selectedSeat = sampleSeats.find((seat) => seat.id === selectedSeatId);
  const summary = useMemo<BookingSummaryData | null>(() => selectedSeat ? {
    match: sampleMatch,
    seats: [selectedSeat],
    ticketPrices: [{ seatId: selectedSeat.id, amount: selectedSeat.price, currency: "GBP" }],
    totalPrice: selectedSeat.price,
  } : null, [selectedSeat]);

  const backToSeats = () => { setShowSummary(false); setStatus("review"); };

  if (showSummary && summary) return <BookingSummary summary={summary} status={status} onContinue={() => setStatus("confirmed")} onBack={backToSeats} />;

  return <>
    <SeatSelectionPanel />
    <div className="booking-continue-row"><p>{selectedSeat ? "Your selected seat is ready to review." : "Select an available seat to continue."}</p><button className="booking-primary-button" type="button" disabled={!selectedSeat} onClick={() => setShowSummary(true)}>Continue to Checkout <span aria-hidden="true">→</span></button></div>
  </>;
}

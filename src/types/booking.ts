import type { Seat } from "@/types/stadium";

export type Match = {
  id: string;
  name: string;
  date: string;
  stadiumName: string;
};

export type SelectedSeat = Pick<Seat, "id" | "standId" | "sectionId" | "rowNumber" | "seatNumber" | "price">;

export type TicketPrice = {
  seatId: string;
  amount: number;
  currency: "GBP";
};

export type BookingSummaryData = {
  match: Match;
  seats: SelectedSeat[];
  ticketPrices: TicketPrice[];
  totalPrice: number;
};

export type BookingStatus = "review" | "confirmed";

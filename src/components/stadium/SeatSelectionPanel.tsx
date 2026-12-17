"use client";

import { useMemo } from "react";
import { sampleSeats } from "@/data/seats";
import { stadiumStands } from "@/data/stadiumSections";
import { useStadiumStore } from "@/stores/useStadiumStore";

export default function SeatSelectionPanel() {
  const selectedStandId = useStadiumStore((state) => state.selectedStandId);
  const selectedSectionId = useStadiumStore((state) => state.selectedSectionId);
  const selectedSeatId = useStadiumStore((state) => state.selectedSeatId);
  const selectSeat = useStadiumStore((state) => state.selectSeat);
  const clearSeatSelection = useStadiumStore((state) => state.clearSeatSelection);

  const stand = stadiumStands.find((item) => item.id === selectedStandId);
  const section = stand?.sections.find((item) => item.id === selectedSectionId);
  const seats = useMemo(
    () => sampleSeats.filter((seat) => seat.sectionId === selectedSectionId),
    [selectedSectionId],
  );
  const rows = useMemo(
    () => Array.from({ length: 5 }, (_, index) => {
      const rowNumber = index + 1;
      return { rowNumber, seats: seats.filter((seat) => seat.rowNumber === rowNumber) };
    }),
    [seats],
  );
  const selectedSeat = seats.find((seat) => seat.id === selectedSeatId);

  if (!section) {
    return <section className="seat-selection-panel seat-selection-empty" aria-live="polite">
      <span className="seat-panel-kicker">SEAT SELECTOR</span>
      <h2>Choose a stand and section</h2>
      <p>Select a section in the 3D viewer to see its sample seat layout.</p>
    </section>;
  }

  return <section className="seat-selection-panel" aria-labelledby="seat-panel-title">
    <div className="seat-panel-heading">
      <div><span className="seat-panel-kicker">{stand?.name} · SAMPLE SEATS</span><h2 id="seat-panel-title">{section.id}</h2></div>
      {selectedSeat && <button className="seat-clear-button" onClick={clearSeatSelection}>Clear seat</button>}
    </div>
    <div className="seat-legend" aria-label="Seat availability legend">
      <span><i className="available" /> Available</span><span><i className="selected" /> Selected</span><span><i className="unavailable" /> Unavailable</span>
    </div>
    <div className="seat-rows">
      {rows.map((row) => <div className="seat-row" key={row.rowNumber}>
        <span className="seat-row-label">ROW {row.rowNumber}</span>
        <div className="seat-row-buttons">
          {row.seats.map((seat) => {
            const isSelected = seat.id === selectedSeatId;
            return <button
              key={seat.id}
              type="button"
              className={`seat-button${isSelected ? " selected" : ""}${seat.status === "unavailable" ? " unavailable" : ""}`}
              disabled={seat.status === "unavailable"}
              aria-pressed={isSelected}
              aria-label={`Row ${seat.rowNumber}, seat ${seat.seatNumber}, £${seat.price}${seat.status === "unavailable" ? ", unavailable" : ""}`}
              onClick={() => selectSeat(seat)}
              title={`${seat.id} · £${seat.price}`}
            >{seat.seatNumber}</button>;
          })}
        </div>
      </div>)}
    </div>
    {selectedSeat ? <div className="selected-seat-details" aria-live="polite">
      <span>SELECTED SEAT</span><strong>Row {selectedSeat.rowNumber} · Seat {selectedSeat.seatNumber}</strong><code>{selectedSeat.id}</code><b>£{selectedSeat.price}</b>
    </div> : <p className="seat-panel-hint">Choose an available seat to view its details and price.</p>}
  </section>;
}

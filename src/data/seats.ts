import type { Seat, SeatStatus } from "@/types/stadium";
import { stadiumStands } from "@/data/stadiumSections";

const basePriceByStand: Record<string, number> = {
  North: 68,
  South: 72,
  East: 88,
  West: 96,
};

type PhysicalSeat = { geometryInstanceIndex: number; position: Seat["position"]; rotation: number };

function getStandSeatRows(standId: string, sectionIndex: number): PhysicalSeat[][] {
  const end = standId === "North" || standId === "South";
  const seatsPerRow = end ? 28 : 42;
  const sectionSeatCount = end ? [9, 9, 10][sectionIndex] : 14;
  const firstSeat = end ? [0, 9, 18][sectionIndex] : sectionIndex * 14;
  const rows: PhysicalSeat[][] = [];

  // Sample five real, separated rows from the existing twelve-row instanced stand.
  // Keep each UI row tied to one physical row, rather than flattening adjacent rows.
  for (const physicalRow of [0, 2, 4, 6, 8]) {
    const distance = 13 + (physicalRow / 11) * 17;
    const y = 2.1 + physicalRow * 0.72;
    const row: PhysicalSeat[] = [];
    for (let localSeat = 0; localSeat < Math.min(sectionSeatCount, 10); localSeat++) {
      const seatIndex = firstSeat + localSeat;
      const along = (seatIndex / (seatsPerRow - 1) - 0.5) * (end ? 27 : 48);
      const position = end
        ? { x: along, y, z: (standId === "North" ? -1 : 1) * (1 + distance) }
        : { x: (standId === "East" ? 1 : -1) * (1 + distance), y, z: along };
      row.push({
        geometryInstanceIndex: physicalRow * seatsPerRow + seatIndex,
        position,
        rotation: end ? (standId === "North" ? 0 : Math.PI) : (standId === "West" ? Math.PI / 2 : -Math.PI / 2),
      });
    }
    rows.push(row);
  }
  return rows;
}

function createSeat(standId: string, sectionId: string, rowNumber: number, seatNumber: number, slot: PhysicalSeat): Seat {
  // A small, deterministic sample for the selection UI; availability is not live inventory.
  const status: SeatStatus =
    (rowNumber === 2 && seatNumber === 4) || (rowNumber === 4 && seatNumber === 8)
      ? "unavailable"
      : "available";

  return {
    id: `${sectionId}-r${String(rowNumber).padStart(2, "0")}-s${String(seatNumber).padStart(2, "0")}`,
    standId,
    sectionId,
    rowNumber,
    seatNumber,
    status,
    price: basePriceByStand[standId] + (6 - rowNumber) * 3,
    position: slot.position,
    geometryInstanceIndex: slot.geometryInstanceIndex,
    rotation: slot.rotation,
  };
}

export const sampleSeats: Seat[] = stadiumStands.flatMap((stand) =>
  stand.sections.flatMap((section, sectionIndex) => {
    const rows = getStandSeatRows(stand.id, sectionIndex);
    return rows.flatMap((slots, index) =>
      slots.map((slot, seatIndex) => createSeat(stand.id, section.id, index + 1, seatIndex + 1, slot)),
    );
  }),
);

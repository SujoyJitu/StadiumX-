export type SeatStatus = "available" | "selected" | "unavailable";

export type Stadium = {
  id: string;
  name: string;
  stands: Stand[];
};

export type Stand = {
  id: string;
  name: string;
  sections: Section[];
};

export type Section = {
  id: string;
  standId: string;
  name: string;
  rows: Row[];
  cameraFocus?: {
    position: [number, number, number];
    target: [number, number, number];
  };
};

export type Row = {
  id: string;
  sectionId: string;
  rowNumber: number;
  seats: Seat[];
};

export type Seat = {
  id: string;
  standId: string;
  sectionId: string;
  rowNumber: number;
  seatNumber: number;
  status: SeatStatus;
  price: number;
  geometryInstanceIndex: number;
  rotation: number;
  position: {
    x: number;
    y: number;
    z: number;
  };
};

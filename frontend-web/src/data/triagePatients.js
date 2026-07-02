/**
 * @typedef {'red' | 'orange' | 'green'} TriageLevel
 */

/**
 * @typedef {Object} Patient
 * @property {string} id
 * @property {string} name
 * @property {TriageLevel} level
 * @property {string} chiefComplaint
 * @property {string} arrivalTime
 * @property {string} room
 * @property {string} notes
 * @property {string} skinFinding
 * @property {number | null} confidence
 */

/** @type {Patient[]} */
export const TRIAGE_PATIENTS = [
  {
    id: "p-001",
    name: "Elena Martinez",
    level: "red",
    chiefComplaint: "Rapidly spreading rash with fever",
    arrivalTime: "2026-06-13T08:12:00",
    room: "Triage Bay 1",
    notes: "Patient reports onset within 24 hours. Prior history of eczema.",
    skinFinding: "Diffuse erythematous plaques, bilateral forearms",
    confidence: 0.91,
  },
  {
    id: "p-002",
    name: "James Okafor",
    level: "orange",
    chiefComplaint: "Persistent lesion, moderate pain",
    arrivalTime: "2026-06-13T08:45:00",
    room: "Triage Bay 3",
    notes: "Lesion unchanged for 5 days. No systemic symptoms reported.",
    skinFinding: "Single 2.1 cm nodule, left shoulder",
    confidence: 0.78,
  },
  {
    id: "p-003",
    name: "Sarah Chen",
    level: "green",
    chiefComplaint: "Routine skin screening follow-up",
    arrivalTime: "2026-06-13T09:05:00",
    room: "Screening Room 2",
    notes: "Stable chronic condition. No acute distress.",
    skinFinding: "Mild comedonal acne, T-zone",
    confidence: 0.84,
  },
  {
    id: "p-004",
    name: "David Kim",
    level: "orange",
    chiefComplaint: "Itching and scaling, sleep disruption",
    arrivalTime: "2026-06-13T09:18:00",
    room: "Triage Bay 2",
    notes: "Topical treatment attempted at home with limited relief.",
    skinFinding: "Scaly patches, flexural surfaces",
    confidence: 0.72,
  },
  {
    id: "p-005",
    name: "Amira Hassan",
    level: "green",
    chiefComplaint: "Annual mole check",
    arrivalTime: "2026-06-13T09:30:00",
    room: "Screening Room 1",
    notes: "Asymptomatic. Family history of melanoma.",
    skinFinding: "Benign-appearing nevi, upper back",
    confidence: 0.88,
  },
];

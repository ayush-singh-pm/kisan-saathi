# 05 · Wireframes: Kisan Saathi 🌾

Low-fidelity wireframes for the MVP. They show **layout and flow only**. Hindi is written in Roman script in this sketch; the real app shows **Devanagari**.

![Kisan Saathi wireframes](kisan-saathi-wireframes.png)

---

## 🔁 User flow

**Setup (once) → Ask by voice → Answer with a clear action → Ask again**
For crop-problem questions, screen 4 is shown instead of screen 3.

---

## 🧩 Screen-by-screen notes

### 1. One-time setup
| Element | Why it's there | PRD link |
|---|---|---|
| District dropdown | Weather and prices must be **local** | US-1, FR-1 |
| Big crop buttons with ticks | Easy to tap on a small phone; no typing | US-1 |
| "Login ki zaroorat nahi" | Removes a barrier; builds trust | Privacy |

### 2. Ask by voice
| Element | Why it's there | PRD link |
|---|---|---|
| **Very big mic button** | Voice is the main way to ask; farmers already use voice search | US-2, FR-2 |
| Quick-tap questions | Help farmers who aren't sure what to ask; also work when there's noise in the field | FR-12, Risk: speech not understood |
| Type box | Backup when voice fails | FR-3 |

### 3. Weather answer with action
| Element | Why it's there | PRD link |
|---|---|---|
| "Aapne poochha" | Farmer can check the app heard them correctly | Risk: speech not understood |
| "Sambhavna hai (70%)" | Honest about uncertainty; never promises rain | AI rule: show uncertainty |
| **Dark "Kya karein" box** | The **action** is the most important part, so it stands out the most | US-4, AI rule: one clear action |
| Big "Sunein" button | Farmer can listen instead of reading | US-3, FR-8 |
| 3-day strip | Quick look at the coming days | US-4 |
| Source and date | Builds trust; shows the data is real and recent | FR-9 |

### 4. Crop problem → expert
| Element | Why it's there | PRD link |
|---|---|---|
| Possible causes + safe first steps | Helpful without pretending to diagnose | US-6 |
| **Bold "Zaroori" box + "KVK ko call karein"** | Serious problems go to a real expert | FR-10, AI rule: crop safety |
| "Hum dawai ka naam ya maatra nahi batate" | Clear and honest about what the app won't do | Non-goal, guardrail metric |

---

## 🎨 Design decisions

1. **Big targets, little text.** Built for low-cost phones, outdoor use and users who prefer listening.
2. **Action first.** The "what to do" box is the most visible thing on the answer screen.
3. **Trust signals everywhere:** what the app heard, the data source and date, and a clear handover to experts.
4. **One flow for everything.** Weather, price and crop questions all start from the same mic button.

### Not shown yet
- **"No data" state:** when a mandi price isn't available, the answer says so clearly and suggests checking Agmarknet or e-NAM, instead of guessing.

---

## ✅ Next
- [ ] Show these sketches to the 2 interviewed farmers and ask what's confusing
- [ ] Build the working prototype

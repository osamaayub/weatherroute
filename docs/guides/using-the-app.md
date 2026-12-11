# 🗺️ Using the app

Plan a trip, compare the routes and read the risk results.

You can follow along locally at http://localhost:5173 or on the [live demo](https://weatherroute-two.vercel.app).

**On this page**

1. [Plan a trip](#1-plan-a-trip)
2. [Read the route cards](#2-read-the-route-cards)
3. [Explore the map](#3-explore-the-map)
4. [Use the forecast slider](#4-use-the-forecast-slider)
5. [Risk levels at a glance](#5-risk-levels-at-a-glance)
6. [Tips](#6-tips)

---

## 1. Plan a trip

The form opens with a sample trip already filled in: **Chicago, IL → Denver, CO**, 24,000 lb, checking every 25 miles, departing now. Change any field, then click **Compare routes**.

| Field | What to enter | Allowed values |
|---|---|---|
| Origin | Where the truck starts | Any place OpenStreetMap knows. "City, ST" works best |
| Destination | Where it is going | Same as origin |
| Departure | Date and time of departure | From 1 hour ago up to 10 days ahead |
| Load weight | Cargo weight in pounds | More than 0, up to 200,000 |
| Weather check | How often to check the forecast | Every 10, 25 or 50 miles |

> [!TIP]
> Smaller intervals (10 miles) give more detail but take slightly longer. 25 miles is a good default.

The first request takes a few seconds because the app calls three public services.

---

## 2. Read the route cards

You get three routes, sorted safest first. The top one is tagged **BEST**.

Each card shows:

| Item | Meaning |
|---|---|
| Distance and duration | From the routing service |
| ETA | Arrival time if you leave at the chosen departure |
| Miles per level | How many miles fall in Low, Moderate, High, Severe and No Travel |
| Average risk | Distance-weighted score from 1 (all Low) to 5 (all No Travel) |

**How "BEST" is chosen**, in order:

1. Fewest **No Travel** miles
2. Fewest **Severe** miles
3. Fewest **High** miles
4. Lowest **average risk**
5. Shortest **travel time**

So a slower route can win if it avoids bad weather. The full rules are in the [Risk model](../reference/risk-model.md#7-recommendation-order).

---

## 3. Explore the map

| On the map | What it shows |
|---|---|
| Route lines | The three routes. Click a card to highlight one |
| Coloured segments | Risk level of each stretch of road |
| Checkpoint dots | Click one to see its arrival time, wind, rain, snow and risk |
| Heatmap | Weather risk along the route corridor |

Turn-by-turn **directions** for the selected route, with an arrival time for each step, are in the collapsible panel under the route list.

---

## 4. Use the forecast slider

The slider below the map goes from **+0 to +48 hours**.

Moving it answers: *"What will the weather be along these same routes N hours later?"*

- Routes are **not** rebuilt. Only the weather is re-checked, so it is quick.
- Each checkpoint is checked at its arrival time **plus** the slider hours.
- The recommendation can change if the weather changes.

> [!NOTE]
> The arrival times shown on the cards stay the same. The slider shifts the forecast time, not the departure.

---

## 5. Risk levels at a glance

| Level | Wind | Rain | Snow |
|---|---|---|---|
| 🟢 Low | under 25 mph | under 0.10 in/hr | under 0.5 in/hr |
| 🟡 Moderate | 25 to under 35 mph | 0.10 to under 0.25 in/hr | 0.5 to under 1.0 in/hr |
| 🟠 High | 35 to under 45 mph | 0.25 to under 0.50 in/hr | 1.0 to under 2.0 in/hr |
| 🔴 Severe | 45 to under 55 mph | 0.50 to 1.00 in/hr | 2.0 to 3.0 in/hr |
| 🟣 No Travel | 55 mph and above | over 1.00 in/hr | over 3.0 in/hr |

**Heavy loads make wind worse:**

- Over **30,000 lb** in 45 to under 55 mph wind → **No Travel**
- Over **40,000 lb** in 35 to under 45 mph wind → **Severe**

A checkpoint takes the **worst** of its wind, rain and snow levels. Exact boundaries are in the [Risk model](../reference/risk-model.md).

---

## 6. Tips

- **To see risk colours,** try a mountain or winter route, for example Denver, CO → Salt Lake City, UT.
- **If a place is not found,** add the state: "Springfield, IL" instead of "Springfield".
- **If you get a 502 error,** a public data service is busy. Wait a minute and try again.

---

[← Installation](installation.md) · [Documentation home](../README.md) · [Testing →](testing.md)

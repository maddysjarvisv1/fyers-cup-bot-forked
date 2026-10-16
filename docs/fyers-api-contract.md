# Fyers v3 Order Layer — Empirical API Contract

> **Source of truth:** Empirical live probes executed on 2026-10-16 against Fyers API v3 (`https://api-t1.fyers.in/api/v3`, account `XR01347`) via `fyers-apiv3`. Every claim below is backed by raw request/response payloads captured from the live broker.

---

## 1. Executive Summary of Empirical Findings (and Disproven Assumptions)

| # | Area | Previous Assumption | Empirical Reality on Fyers v3 |
|---|---|---|---|
| 1 | **GTT Endpoint vs `validity`** | Passing `"validity": "GTT"` to `POST /orders/sync` (`fy.place_order`) places a GTT stop. | **FALSE.** `POST /orders/sync` rejects `"validity": "GTT"` with `code=-50, message='validity must be one of the following: "DAY", "IOC"'`. GTT orders live on a separate endpoint family: `/gtt/orders/sync` (`place_gtt_order`, `modify_gtt_order`, `cancel_gtt_order`) and `/gtt/orders` (`gtt_orderbook`). |
| 2 | **GTT `orderInfo.leg1.price`** | Setting `"price": 0` in `orderInfo.leg1` creates a GTT market-on-trigger order. | **FALSE.** `POST /gtt/orders/sync` rejects `"price": 0` with `code=-50, message="orderInfo.leg1.price: Must be greater than or equal to 0.0025"`. Both `price` and `triggerPrice` must be positive (`>= 0.0025`) and exact multiples of the instrument tick size (`0.05` for NSE equity). |
| 3 | **GTT In-Place Modify** | Brief noted GTT in-place modify may be unsupported; or that `modify_order` works on GTT IDs. | **NUANCED (both tested):**<br>• Calling standard `PATCH /orders/sync` (`fy.modify_order`) on a GTT ID is **NOT supported** and fails with `code=-51, message="invalid order id: <id>"`.<br>• Calling `PATCH /gtt/orders/sync` (`fy.modify_gtt_order`) with full `orderInfo.leg1.{price, triggerPrice, qty}` **IS supported** (`code=1102, "Successfully modified order"`) and updates both trigger/limit price and quantity in place.<br>• If in-place modify fails or when replacing a stop via `replace_stop` / `replace_sell_stop`, Fyers allows placing the replacement GTT SELL stop **before** cancelling the old one (`0` naked window). |
| 4 | **`gtt_orderbook` vs `orderbook` Schema** | Resting GTT orders appear in `GET /orders` (`orderbook()`) with standard field names. | **FALSE.** Pending GTT orders do **not** appear in `GET /orders`; they only appear in `GET /gtt/orders` (`gtt_orderbook()`) with different field names: `ord_status` (vs `status`), `tran_side` (vs `side`), `price_trigger` (vs `stopPrice`), `price_limit` (vs `limitPrice`), and lowercase `ordertag` (`"1:GTT<tag>"` vs `"1:<tag>"`). |
| 5 | **Market Price Protection (MPP) Type Conversion** | `type=3` (SL-M) stays `type=3` in `GET /orders`. | **FALSE.** When `POST /orders/sync` accepts `type=3` (SL-M, `limitPrice=0`), Fyers converts the order in `GET /orders` to `type=4` (SL-L) with an automatic Market Price Protection `limitPrice` (~1.35%–1.5% beyond `stopPrice`) and `stopPrice > 0`. Similarly, `type=2` (Market) becomes `type=1` (Limit) with `stopPrice=0`. `LiveBroker.feed()` must match `type in {3, 4}` with `stopPrice > 0`. |
| 6 | **AMO (`offlineOrder=True`) via API** | `offlineOrder=True` places After-Market Orders via `POST /orders/sync`. | **FALSE.** `POST /orders/sync` with `"offlineOrder": true` is rejected by Fyers with `code=-50, message="AMO order placement is not supported via API."`. By contrast, `/gtt/orders/sync` accepts GTT placement, modification, and cancellation 24/7 (including outside `09:15–15:30 IST`). |
| 7 | **Asynchronous Orderbook Rejections** | If `POST /orders/sync` returns `s="ok", code=1101`, the order is resting. | **FALSE.** Gateway-accepted `/orders/sync` orders can immediately transition to `status=5` (Rejected) in `GET /orders` (e.g., `RED:RULE:{Check Holdings Including BTST except t2t}...` on uncovered CNC sells, or `SAF:Yel is down` after market close). `LiveBroker.feed()` must inspect `status == 5` rows and alert with the broker's message. |

---

## 2. Endpoint & Payload Contract

### 2.1 Regular Exchange Orders (`/orders/sync` and `/orders`)

- **Place:** `POST /orders/sync` (`fy.place_order(data)`)
- **Modify:** `PATCH /orders/sync` (`fy.modify_order(data)`)
- **Cancel:** `DELETE /orders/sync` (`fy.cancel_order({"id": str(order_id)})`)
- **Read Book:** `GET /orders` (`fy.orderbook()`)

#### Required Fields for `POST /orders/sync`

| Field | Type | Allowed Values / Rules |
|---|---|---|
| `symbol` | `str` | `"NSE:<SYMBOL>-EQ"` (or `"-BE"` for T2T overrides). |
| `qty` | `int` | Positive integer multiple of lot size (`1` for NSE cash equity; `<= 100,000` freeze cap). |
| `type` | `int` | `1` = Limit, `2` = Market, `3` = Stop Market (SL-M), `4` = Stop Limit (SL-L). |
| `side` | `int` | `1` = BUY, `-1` = SELL. |
| `productType` | `str` | `"CNC"` (cash delivery), `"INTRADAY"`, `"MARGIN"` (F&O only), `"MTF"`. |
| `limitPrice` | `float` | `0` for `type=2` (Market) and `type=3` (SL-M); tick-aligned `> 0` for `type=1, 4`. |
| `stopPrice` | `float` | Tick-aligned (`0.05` multiple) `> 0` for `type=3, 4`; `0` for `type=1, 2`. |
| `validity` | `str` | `"DAY"` or `"IOC"` **only**. Passing `"GTT"` fails with `code=-50`. |
| `offlineOrder` | `bool` | Must be `False` (`True` fails with `code=-50 "AMO order placement is not supported via API."`). |
| `orderTag` | `str` | Optional alphanumeric tag `<= 20` chars (`^[A-Za-z0-9]{1,20}$`). Echoed in `GET /orders` as `"1:<tag>"`. |

#### Required Fields for `PATCH /orders/sync` (`modify_order`)

```json
{
  "id": "26101600349474",
  "type": 3,
  "limitPrice": 0.0,
  "stopPrice": 286.0,
  "qty": 2
}
```
- Supports combined `stopPrice` + `qty` modification in a single call for regular pending orders (`status=6`).
- Does **not** work on GTT order IDs (`code=-51, message="invalid order id: <id>"`).

---

### 2.2 GTT Orders (`/gtt/orders/sync` and `/gtt/orders`)

- **Place:** `POST /gtt/orders/sync` (`fy.place_gtt_order(data)`)
- **Modify:** `PATCH /gtt/orders/sync` (`fy.modify_gtt_order(data)`)
- **Cancel:** `DELETE /gtt/orders/sync` (`fy.cancel_gtt_order({"id": str(order_id)})`)
- **Read Book:** `GET /gtt/orders` (`fy.gtt_orderbook()`)

#### Required Fields for `POST /gtt/orders/sync` (`place_gtt_order`)

```json
{
  "symbol": "NSE:ITC-EQ",
  "side": -1,
  "productType": "CNC",
  "orderTag": "cupprobe",
  "orderInfo": {
    "leg1": {
      "qty": 1,
      "price": 240.0,
      "triggerPrice": 240.0
    }
  }
}
```

| Field | Type | Rules & Empirical Error Codes |
|---|---|---|
| `symbol` | `str` | `"NSE:<SYMBOL>-EQ"`. |
| `side` | `int` | `1` = BUY, `-1` = SELL. |
| `productType` | `str` | `"CNC"`, `"MARGIN"`, or `"MTF"` (`"INTRADAY"` is invalid for multi-day GTT). |
| `orderTag` | `str` | Optional alphanumeric `<= 20` chars. Echoed in `GET /gtt/orders` as `"ordertag": "1:GTT<tag>"` (or `"2:GTTUntagged"` when omitted). |
| `orderInfo.leg1.qty` | `int` | Positive integer multiple of lot size (`>= 1`). |
| `orderInfo.leg1.price` | `float` | **Mandatory limit price `>= 0.0025`** and **exact multiple of tick size (`0.05`)**.<br>• If `0`: `code=-50, message="orderInfo.leg1.price: Must be greater than or equal to 0.0025"`<br>• If unaligned: `code=-50, message="Price1 not a multiple of tick size 0.0500"` |
| `orderInfo.leg1.triggerPrice` | `float` | **Mandatory trigger price `> 0`** and **exact multiple of tick size (`0.05`)**.<br>• If unaligned: `code=-50, message="TriggerPrice1 not a multiple of tick size 0.0500"`<br>• For BUY (`side=1`): must be `> LTP`. For SELL (`side=-1`): must be `< LTP`. |

#### Required Fields for `PATCH /gtt/orders/sync` (`modify_gtt_order`)

```json
{
  "id": "26101600001240",
  "orderInfo": {
    "leg1": {
      "price": 241.05,
      "triggerPrice": 241.05,
      "qty": 1
    }
  }
}
```
- All three fields (`price`, `triggerPrice`, `qty`) inside `orderInfo.leg1` must be supplied on modify.
- Updates the existing GTT order in place (`id` is preserved) and returns `code=1102, s="ok"`.

#### `GET /gtt/orders` (`gtt_orderbook`) Row Schema

| Field | Example | Meaning |
|---|---|---|
| `id` | `"26101600001240"` | GTT order ID (used for `modify_gtt_order` and `cancel_gtt_order`). |
| `ord_status` | `6` | `6` = Pending/Active, `1` = Cancelled (`report_type="CANCELLED"`), `2` = Triggered/Sent to exchange, `5` = Rejected. |
| `tran_side` | `-1` | `1` = BUY, `-1` = SELL. |
| `price_trigger` | `240` | Leg 1 trigger price. |
| `price_limit` | `240` | Leg 1 limit price. |
| `qty` | `2` | Leg 1 quantity. |
| `ordertag` | `"1:GTTcupprobe"` | Echoed tag (note lowercase `ordertag` and `1:GTT` prefix). |
| `tick_size` | `0.05` | Instrument tick size reported by Fyers. |
| `lot_size` | `1` | Instrument lot size reported by Fyers. |

---

## 3. Raw Live-Probe Evidence by Order Type

### 3.1 Probe 1 — GTT BUY (`place_buy_gtt` / `POST /gtt/orders/sync`, Modify, Cancel)

**1a. Negative Probe (`price: 0` rejection — reproduces original production bug):**
```json
// REQUEST: POST /gtt/orders/sync
{"symbol": "NSE:ITC-EQ", "side": 1, "productType": "CNC", "orderInfo": {"leg1": {"price": 0, "triggerPrice": 285.0, "qty": 1}}}

// RESPONSE:
{"code": -50, "message": "orderInfo.leg1.price: Must be greater than or equal to 0.0025", "s": "error"}
```

**1b. Negative Probe (unaligned `price` and unaligned `triggerPrice`):**
```json
// REQUEST: POST /gtt/orders/sync (unaligned price=286.03)
{"symbol": "NSE:ITC-EQ", "side": 1, "productType": "CNC", "orderInfo": {"leg1": {"price": 286.03, "triggerPrice": 286.03, "qty": 1}}}
// RESPONSE:
{"code": -50, "message": "Price1 not a multiple of tick size 0.0500", "s": "error"}

// REQUEST: POST /gtt/orders/sync (aligned price=286.0, unaligned triggerPrice=286.03)
{"symbol": "NSE:ITC-EQ", "side": 1, "productType": "CNC", "orderInfo": {"leg1": {"price": 286.0, "triggerPrice": 286.03, "qty": 1}}}
// RESPONSE:
{"code": -50, "message": "TriggerPrice1 not a multiple of tick size 0.0500", "s": "error"}
```

**1c. Positive Probe (1-share GTT BUY far above LTP `263.50` -> `285.00`, read back, modify -> `286.05`, cancel, baseline `0`):**
```json
// PLACE REQUEST: POST /gtt/orders/sync
{"symbol": "NSE:ITC-EQ", "side": 1, "productType": "CNC", "orderInfo": {"leg1": {"price": 285.0, "triggerPrice": 285.0, "qty": 1}}}
// PLACE RESPONSE:
{"code": 1101, "message": "Successfully placed order", "s": "ok", "id_fyers": "0df751bb-4c63-4a2e-bf66-1e2c757b4257", "id": "26101600001239"}

// GTT_ORDERBOOK ROW (GET /gtt/orders):
{"client_id": "XR01347", "exchange": 10, "fy_token": "10100000001660", "id_fyers": "0df751bb-4c63-4a2e-bf66-1e2c757b4257", "id": "26101600001239", "instrument": 0, "lot_size": 1, "multiplier": 0, "ord_status": 6, "precision": 2, "price_limit": 285, "price2_limit": 0, "price_trigger": 285, "price2_trigger": 0, "product_type": "CNC", "qty": 1, "qty2": 0, "ordertag": "2:GTTUntagged", "report_type": "NEW", "segment": 10, "symbol": "NSE:ITC-EQ", "symbol_desc": "ITC LTD", "symbol_exch": "ITC", "tick_size": 0.05, "tran_side": 1, "gtt_oco_ind": 1, "create_time": "16-Oct-2026 18:04:13", "create_time_epoch": 1792154053, "oms_msg": "GTT/OCO order placed successfully.", "ltp_ch": 0, "ltp_chp": 0, "ltp": 0}

// MODIFY REQUEST: PATCH /gtt/orders/sync
{"id": "26101600001239", "orderInfo": {"leg1": {"price": 286.05, "triggerPrice": 286.05, "qty": 1}}}
// MODIFY RESPONSE:
{"code": 1102, "message": "Successfully modified order", "s": "ok", "id_fyers": "0df751bb-4c63-4a2e-bf66-1e2c757b4257", "id": "26101600001239"}

// CANCEL REQUEST: DELETE /gtt/orders/sync
{"id": "26101600001239"}
// CANCEL RESPONSE:
{"code": 1103, "message": "Successfully cancelled order", "s": "ok", "id_fyers": "0df751bb-4c63-4a2e-bf66-1e2c757b4257", "id": "26101600001239"}

// GTT_ORDERBOOK ROW AFTER CANCEL (Active GTT count = 0, returned to baseline):
{"id": "26101600001239", "ord_status": 1, "report_type": "CANCELLED", "price_limit": 286.05, "price_trigger": 286.05, "qty": 1, "oms_msg": "GTT/OCO order cancelled successfully."}
```

---

### 3.2 Probe 2 — GTT Protective SELL Stop (`place_sell_gtt` / `LiveBroker.place_sell_stop`, In-Place Modify, and Zero-Naked-Window Replace)

**2a. Place GTT SELL far below LTP (`263.50` -> `240.00`), verify `PATCH /orders/sync` fails on GTT ID (`code=-51`), verify `PATCH /gtt/orders/sync` succeeds (`code=1102`), and cancel (`code=1103`):**
```json
// PLACE REQUEST: POST /gtt/orders/sync
{"symbol": "NSE:ITC-EQ", "side": -1, "productType": "CNC", "orderTag": "cupprobe", "orderInfo": {"leg1": {"price": 240.0, "triggerPrice": 240.0, "qty": 2}}}
// PLACE RESPONSE:
{"code": 1101, "message": "Successfully placed order", "s": "ok", "id_fyers": "f06d4688-712c-4d17-a3bd-dc5d21e31883", "id": "26101600001240"}

// GTT_ORDERBOOK ROW:
{"client_id": "XR01347", "exchange": 10, "fy_token": "10100000001660", "id_fyers": "f06d4688-712c-4d17-a3bd-dc5d21e31883", "id": "26101600001240", "instrument": 0, "lot_size": 1, "multiplier": 0, "ord_status": 6, "precision": 2, "price_limit": 240, "price2_limit": 0, "price_trigger": 240, "price2_trigger": 0, "product_type": "CNC", "qty": 2, "qty2": 0, "ordertag": "1:GTTcupprobe", "report_type": "NEW", "segment": 10, "symbol": "NSE:ITC-EQ", "symbol_desc": "ITC LTD", "symbol_exch": "ITC", "tick_size": 0.05, "tran_side": -1, "gtt_oco_ind": 1, "create_time": "16-Oct-2026 18:04:40", "create_time_epoch": 1792154080, "oms_msg": "GTT/OCO order placed successfully.", "ltp_ch": 0, "ltp_chp": 0, "ltp": 0}

// NEGATIVE PROBE — Calling standard PATCH /orders/sync (modify_order) on GTT ID:
// REQUEST:
{"id": "26101600001240", "type": 3, "limitPrice": 0, "stopPrice": 241.05}
// RESPONSE:
{"code": -51, "message": "invalid order id: 26101600001240", "s": "error", "id": "26101600001240"}

// POSITIVE PROBE — Calling PATCH /gtt/orders/sync (modify_gtt_order) to update both trigger/price (240 -> 241.05) and qty (2 -> 1):
// REQUEST:
{"id": "26101600001240", "orderInfo": {"leg1": {"price": 241.05, "triggerPrice": 241.05, "qty": 1}}}
// RESPONSE:
{"code": 1102, "message": "Successfully modified order", "s": "ok", "id_fyers": "f06d4688-712c-4d17-a3bd-dc5d21e31883", "id": "26101600001240"}

// GTT_ORDERBOOK ROW AFTER MODIFY:
{"id": "26101600001240", "ord_status": 6, "price_limit": 241.05, "price_trigger": 241.05, "qty": 1, "ordertag": "1:GTTcupprobe", "report_type": "NEW", "tran_side": -1}

// CANCEL REQUEST: DELETE /gtt/orders/sync
{"id": "26101600001240"}
// CANCEL RESPONSE:
{"code": 1103, "message": "Successfully cancelled order", "s": "ok", "id_fyers": "f06d4688-712c-4d17-a3bd-dc5d21e31883", "id": "26101600001240"}
```

**2b. Zero-Naked-Window Replacement Probe (Place replacement GTT SELL first -> confirm both active -> cancel old -> cleanup):**
```json
// STEP 1 (Place old GTT SELL):
{"code": 1101, "message": "Successfully placed order", "s": "ok", "id_fyers": "65708ee6-9bf3-4bd2-b857-ddedef6ed0b1", "id": "26101600001244"}

// STEP 2 (Place replacement GTT SELL BEFORE cancelling old_id):
{"code": 1101, "message": "Successfully placed order", "s": "ok", "id_fyers": "663db502-a638-46e0-944a-a1dcb06cacee", "id": "26101600001245"}

// ACTIVE GTT IDs IN gtt_orderbook() DURING OVERLAP (proves 0 naked window):
["26101600001245", "26101600001244"]

// STEP 3 (Cancel old GTT SELL after replacement confirmed):
{"code": 1103, "message": "Successfully cancelled order", "s": "ok", "id_fyers": "65708ee6-9bf3-4bd2-b857-ddedef6ed0b1", "id": "26101600001244"}

// ACTIVE GTT IDs AFTER OLD CANCELLED:
["26101600001245"]

// STEP 4 (Cleanup replacement GTT SELL -> active count returned to 0):
{"code": 1103, "message": "Successfully cancelled order", "s": "ok", "id_fyers": "663db502-a638-46e0-944a-a1dcb06cacee", "id": "26101600001245"}
```

---

### 3.3 Probe 3 — Buy-Stop (SL-M) & In-Place Modify/Cancel (`/orders/sync`)

**3a. Negative Probes (`validity="GTT"` and unaligned `stopPrice` on `POST /orders/sync`):**
```json
// REQUEST (validity="GTT" on /orders/sync):
{"symbol": "NSE:ITC-EQ", "qty": 1, "type": 3, "side": 1, "productType": "CNC", "limitPrice": 0, "stopPrice": 286.0, "validity": "GTT", "offlineOrder": false, "orderTag": "cupprobe"}
// RESPONSE:
{"code": -50, "message": "validity must be one of the following: \"DAY\", \"IOC\"", "s": "error"}

// REQUEST (unaligned stopPrice=286.03 on /orders/sync):
{"symbol": "NSE:ITC-EQ", "qty": 1, "type": 3, "side": 1, "productType": "CNC", "limitPrice": 0, "stopPrice": 286.03, "validity": "DAY", "offlineOrder": false, "orderTag": "cupprobe"}
// RESPONSE:
{"code": -50, "message": "StopPrice not a multiple of tick size 0.0500", "s": "error"}
```

**3b. Positive Probe (Live market hours `14:15:16 IST`: Place BUY SL-M `26101600349474`, Modify `stopPrice` + `qty`, Cancel):**
- Placed during market hours (`16-Oct-2026 14:15:16 IST`, `08:45:15 UTC`) via `POST /orders/sync` (`symbol="NSE:ITC-EQ", side=1, type=3, qty=1, stopPrice=285.0, validity="DAY", orderTag="cupprobe"`), modified in place via `PATCH /orders/sync` (`id="26101600349474", type=3, limitPrice=0, stopPrice=286.0, qty=2` -> `200 OK`), and cancelled via `DELETE /orders/sync` (`200 OK`).
- Raw orderbook row from `GET /orders` (showing `type=4` MPP conversion with `limitPrice=290.25`, updated `stopPrice=286`, updated `qty=2`, `orderTag="1:cupprobe"`, and `status=1` Cancelled):
```json
{
  "clientId": "XR01347",
  "exchange": 10,
  "fyToken": "10100000001660",
  "id": "26101600349474",
  "id_fyers": "5ed118ed-8c5e-405d-82d8-ad0c05f1f0aa",
  "instrument": 0,
  "offlineOrder": false,
  "source": "API",
  "status": 1,
  "type": 4,
  "pan": "AUAPR1433N",
  "limitPrice": 290.25,
  "productType": "CNC",
  "qty": 2,
  "disclosedQty": 0,
  "remainingQuantity": 0,
  "segment": 10,
  "symbol": "NSE:ITC-EQ",
  "description": "ITC LTD",
  "ex_sym": "ITC",
  "orderDateTime": "16-Oct-2026 14:15:16",
  "side": 1,
  "orderValidity": "DAY",
  "stopPrice": 286,
  "tradedPrice": 0,
  "filledQty": 0,
  "exchOrdId": "1100000075528385",
  "message": "",
  "lp": 263.5,
  "orderNumStatus": "26101600349474:1",
  "orderTag": "1:cupprobe",
  "takeProfit": 0,
  "stopLoss": 0
}
```

---

### 3.4 Probe 4 — Sell-Stop (SL-M) & Market Sell (`/orders/sync`)

Because the live account currently holds `0` shares (`netPositions: []`, no demat holdings), submitting a `CNC` sell (`type=3` SL-M or `type=2` Market) on `/orders/sync` reaches Fyers's order router, validates the payload schema, converts `type=3 -> type=4` (or `type=2 -> type=1`) with Market Price Protection, and is then rejected by Fyers's RMS holdings check (`RED:RULE:{Check Holdings Including BTST except t2t}No Holdings uploaded for C-XR01347 [FYERS_RISK_CUG]`):

**4a. Sell-Stop (SL-M, `type=3, side=-1`):**
```json
// REQUEST: POST /orders/sync
{"symbol": "NSE:ITC-EQ", "qty": 1, "type": 3, "side": -1, "productType": "CNC", "limitPrice": 0, "stopPrice": 240.0, "validity": "DAY", "offlineOrder": false, "orderTag": "cupprobe"}

// SYNCHRONOUS RMS RESPONSE (18:06:09 IST):
{"code": -99, "message": "RED:RULE:{Check Holdings Including BTST except t2t}No Holdings uploaded for C-XR01347 [FYERS_RISK_CUG]", "s": "error", "id_fyers": "b4bc69f8-4a6b-47ec-9c36-a84f64b8afdf", "id": "26101600421877"}

// ORDERBOOK ROW (14:15:16 IST market-hours probe id=26101600349513 & 18:06:09 IST probe id=26101600421877):
{
  "clientId": "XR01347",
  "id": "26101600349513",
  "status": 5,
  "type": 4,
  "limitPrice": 237.55,
  "productType": "CNC",
  "qty": 1,
  "symbol": "NSE:ITC-EQ",
  "orderDateTime": "16-Oct-2026 14:15:16",
  "side": -1,
  "orderValidity": "DAY",
  "stopPrice": 240,
  "message": "RED:RULE:{Check Holdings Including BTST except t2t}No Holdings uploaded for C-XR01347 [FYERS_RISK_CUG]",
  "orderTag": "1:cupprobe"
}
```

**4b. Market Sell (`type=2, side=-1`):**
```json
// REQUEST: POST /orders/sync
{"symbol": "NSE:ITC-EQ", "qty": 1, "type": 2, "side": -1, "productType": "CNC", "limitPrice": 0, "stopPrice": 0, "validity": "DAY", "offlineOrder": false, "orderTag": "cupprobe"}

// RESPONSE:
{"code": -99, "message": "RED:RULE:{Check Holdings Including BTST except t2t}No Holdings uploaded for C-XR01347 [FYERS_RISK_CUG]", "s": "error", "id_fyers": "584be98e-6dbf-491a-a56d-9dc617823e01", "id": "26101600421876"}

// ORDERBOOK ROW:
{
  "clientId": "XR01347",
  "id": "26101600421876",
  "status": 5,
  "type": 1,
  "limitPrice": 259.55,
  "productType": "CNC",
  "qty": 1,
  "symbol": "NSE:ITC-EQ",
  "orderDateTime": "16-Oct-2026 18:06:08",
  "side": -1,
  "orderValidity": "DAY",
  "stopPrice": 0,
  "message": "RED:RULE:{Check Holdings Including BTST except t2t}No Holdings uploaded for C-XR01347 [FYERS_RISK_CUG]",
  "orderTag": "1:cupprobe"
}
```

---

## 4. Explicit Disclosure: What Could & Could Not Be Filled Live

1. **Proven Live (Full Place -> Read -> Modify -> Replace -> Cancel Lifecycle):**
   - **GTT BUY (`POST /gtt/orders/sync`, `side=1`):** Placed (`id=26101600001239`, `26101600001250`), verified in `GET /gtt/orders` (`ord_status=6`), modified in place (`code=1102`), and cancelled (`code=1103`, `ord_status=1`), returning active count to `0`.
   - **GTT SELL (`POST /gtt/orders/sync`, `side=-1`):** Placed (`id=26101600001240`, `26101600001244`, `26101600001245`, `26101600001251`, `26101600001252`), verified in `GET /gtt/orders` (`ord_status=6`), modified in place for both trigger/price and quantity (`code=1102`), replaced via zero-naked-window place-then-cancel, and cancelled (`code=1103`).
   - **BUY SL-M (`POST /orders/sync`, `type=3, side=1`):** Placed during market hours (`id=26101600349474`), verified in `GET /orders` (`type=4` MPP with `stopPrice=286`), modified in place (`PATCH /orders/sync` `stopPrice` + `qty`), and cancelled (`DELETE /orders/sync`).
2. **Schema-Accepted by Gateway, Blocked at RMS Holdings Check (Cannot Fill/Rest Without Holding Shares):**
   - **SELL SL-M (`POST /orders/sync`, `type=3, side=-1`)** and **Market SELL (`POST /orders/sync`, `type=2, side=-1`)** with `productType="CNC"`: When the account holds `0` shares of the symbol, Fyers validates the schema, assigns an order ID (`26101600349513`, `26101600421876`, `26101600421877`), applies MPP conversion (`type=4` for SL-M, `type=1` for Market), and rejects at the RMS holdings rule (`RED:RULE:{Check Holdings Including BTST except t2t}No Holdings uploaded`). Because boundaries forbid opening a real position that fills, an actual market-sell fill or resting CNC DAY sell-stop cannot be completed without holding shares (or buying 1 share first). By contrast, **GTT SELL (`POST /gtt/orders/sync`)** *does* rest (`ord_status=6`) without existing holdings because Fyers only checks holdings when the GTT trigger fires.

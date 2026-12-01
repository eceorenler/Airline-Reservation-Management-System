"""Generates database/06_demo_data.sql (extra demo data for the interface).
Run from the project folder:  python tools/make_demo_data.py
"""
import random
import datetime as dt
from pathlib import Path

random.seed(307)
OUT = Path(__file__).resolve().parent.parent / "database" / "06_demo_data.sql"

# ---------------------------------------------------------------- existing data
AIRCRAFT = {  # id: (model, capacity, status, rows)
    1: ("Boeing 737-800", 189, "Active", 31),
    2: ("Airbus A320", 180, "Active", 30),
    3: ("Boeing 737-800", 189, "Active", 31),
    4: ("Airbus A321", 220, "Active", 36),
    5: ("Boeing 787-9", 296, "Active", 49),
    6: ("Airbus A320", 180, "Active", 30),
    7: ("Boeing 737-800", 189, "Maintenance", 31),
    8: ("Airbus A321", 220, "Active", 36),
    9: ("Boeing 787-9", 296, "Inactive", 49),
    10: ("Airbus A320", 180, "Active", 30),
}
EXISTING_SEATS = {
    1: [("1A","First"),("1F","First"),("2C","Business"),("3D","Business"),("4B","Business"),("12A","Economy"),("13B","Economy"),("14C","Economy"),("15E","Economy"),("16F","Economy")],
    2: [("2A","First"),("2F","First"),("5C","Business"),("6D","Business"),("7B","Business"),("11A","Economy"),("12E","Economy"),("13C","Economy"),("14D","Economy"),("15F","Economy")],
    3: [("3A","First"),("3F","First"),("8B","Business"),("9C","Business"),("10D","Business"),("16A","Economy"),("17E","Economy"),("18C","Economy"),("19D","Economy"),("20F","Economy")],
    4: [("4A","First"),("4F","First"),("11B","Business"),("12C","Business"),("13D","Business"),("17A","Economy"),("18B","Economy"),("19C","Economy"),("20E","Economy"),("21F","Economy")],
    5: [("5A","First"),("5F","First"),("14B","Business"),("15C","Business"),("16D","Business"),("22A","Economy"),("23B","Economy"),("24C","Economy"),("25E","Economy"),("26F","Economy")],
    6: [("6A","First"),("6F","First"),("17B","Business"),("18D","Business"),("19E","Business"),("23A","Economy"),("24B","Economy"),("25C","Economy"),("26E","Economy"),("27F","Economy")],
    7: [("7A","First"),("7F","First"),("20B","Business"),("21C","Business"),("22D","Business"),("25A","Economy"),("26B","Economy"),("27C","Economy"),("28E","Economy"),("29F","Economy")],
    8: [("8A","First"),("8F","First"),("23D","Business"),("24E","Business"),("25D","Business"),("28A","Economy"),("29B","Economy"),("30C","Economy"),("31E","Economy"),("32F","Economy")],
    9: [("9A","First"),("9F","First"),("26C","Business"),("27D","Business"),("28D","Business"),("31A","Economy"),("32B","Economy"),("33C","Economy"),("34E","Economy"),("35F","Economy")],
    10: [("10A","First"),("10F","First"),("22B","Business"),("24D","Business"),("25B","Business"),("26A","Economy"),("27B","Economy"),("28C","Economy"),("29E","Economy"),("30F","Economy")],
}
EXISTING_FLIGHTS = [  # aircraft, dep, arr
    (1, "2026-11-21 08:30", "2026-11-21 09:45"), (2, "2026-11-21 14:45", "2026-11-21 22:00"),
    (3, "2026-11-22 09:00", "2026-11-22 10:35"), (4, "2026-11-22 15:25", "2026-11-22 16:35"),
    (5, "2026-11-23 10:00", "2026-11-23 21:50"), (6, "2026-11-24 03:30", "2026-11-24 07:20"),
    (8, "2026-11-24 12:15", "2026-11-24 14:20"), (10, "2026-11-25 08:00", "2026-11-25 09:55"),
    (1, "2026-11-26 16:50", "2026-11-26 18:35"), (2, "2026-11-16 09:35", "2026-11-16 15:50"),
]
EXISTING_FLIGHT_NUMBERS = {"EA1011","EA5021","EA6034","EA2045","EA1056","EA3067","EA1078","EA7089","EA8090","EA1103"}
EXISTING_EMAILS = ["eceorenler@email.com","yusufcanakgunes@email.com","parsordu23@email.com","muallatezakar@email.com",
                   "iremucur@email.com","okanyenice@email.com","mustafatuncel@email.com","cantanyeli@email.com",
                   "giorgiosmaronidis@email.com","yazanmousa@email.com"]
SEAT_FEE = 500

# ---------------------------------------------------------------- 1. seats (full cabins)
LETTER_TYPE = {"A": "Window", "B": "Middle", "C": "Aisle", "D": "Aisle", "E": "Middle", "F": "Window"}

def bands(aircraft_id):
    rows = {c: [int(n[:-1]) for n, cl in EXISTING_SEATS[aircraft_id] if cl == c] for c in ("First","Business","Economy")}
    return max(rows["First"]), max(rows["Business"])  # First 1..f, Business f+1..b, Economy b+1..

seat_rows = []          # (aircraft, seat, class, type)
seats_by_aircraft = {}
for ac, (_, cap, _, nrows) in AIRCRAFT.items():
    f_end, b_end = bands(ac)
    existing = {n: cl for n, cl in EXISTING_SEATS[ac]}
    all_seats = []
    for r in range(1, nrows + 1):
        cl = "First" if r <= f_end else "Business" if r <= b_end else "Economy"
        for L in "ABCDEF":
            n = f"{r}{L}"
            if n in existing:
                all_seats.append((n, existing[n]))
            else:
                seat_rows.append((ac, n, cl, LETTER_TYPE[L]))
                all_seats.append((n, cl))
    assert len(all_seats) <= cap, (ac, len(all_seats), cap)
    seats_by_aircraft[ac] = [n for n, _ in all_seats]

# ---------------------------------------------------------------- 2. flights
AIRPORT = {"IST","SAW","HAM","MAD","PSA","AMS","ORY","ADB","JFK","LHR","ATH","DXB"}
ROUTES = {  # (from, to): (duration minutes, base price, outbound number, return number)
    ("IST","LHR"): (240, 3400, "EA4101", "EA4102"),
    ("IST","AMS"): (220, 2900, "EA4111", "EA4112"),
    ("IST","MAD"): (270, 3600, "EA4121", "EA4122"),
    ("IST","DXB"): (250, 4300, "EA4131", "EA4132"),
    ("IST","ATH"): (90, 1700, "EA4141", "EA4142"),
    ("IST","ORY"): (230, 3100, "EA4151", "EA4152"),
    ("IST","ADB"): (75, 1200, "EA4161", "EA4162"),
    ("SAW","ADB"): (70, 1100, "EA4171", "EA4172"),
    ("SAW","HAM"): (200, 2800, "EA4181", "EA4182"),
    ("IST","PSA"): (170, 2600, "EA4191", "EA4192"),
    ("IST","JFK"): (660, 17500, "EA4201", "EA4202"),
}
for (a, b), (_, _, n1, n2) in ROUTES.items():
    assert a in AIRPORT and b in AIRPORT and a != b
    assert n1 not in EXISTING_FLIGHT_NUMBERS and n2 not in EXISTING_FLIGHT_NUMBERS

DATES = [dt.date(2026, 12, 5) + dt.timedelta(days=4 * i) for i in range(15)]   # 5 Dec 2026 .. 30 Jan 2027
NARROW = [1, 2, 3, 4, 6, 8, 10]
OTHER_ROUTES = [r for r in ROUTES if r not in (("IST","LHR"), ("IST","JFK"))]

flights = []  # dict(number, aircraft, from, to, dep, arr, price, status)
def add_round_trip(day, aircraft, route, out_hour, out_min):
    dur, price, n_out, n_back = ROUTES[route]
    price = round(price * random.uniform(0.9, 1.15) / 50) * 50
    dep = dt.datetime.combine(day, dt.time(out_hour, out_min))
    arr = dep + dt.timedelta(minutes=dur)
    back_dep = arr + dt.timedelta(minutes=random.choice([75, 90, 105, 120]))
    back_arr = back_dep + dt.timedelta(minutes=dur)
    back_price = round(price * random.uniform(0.92, 1.08) / 50) * 50
    flights.append(dict(number=n_out, aircraft=aircraft, frm=route[0], to=route[1], dep=dep, arr=arr, price=price))
    flights.append(dict(number=n_back, aircraft=aircraft, frm=route[1], to=route[0], dep=back_dep, arr=back_arr, price=back_price))

for i, day in enumerate(DATES):
    rotation = NARROW[i % len(NARROW):] + NARROW[:i % len(NARROW)]
    add_round_trip(day, rotation[0], ("IST","LHR"), 8, 30)                     # IST-LHR every date
    for k, route in enumerate(random.sample(OTHER_ROUTES, 3)):
        add_round_trip(day, rotation[k + 1], route, random.choice([6, 7, 9, 10, 12]), random.choice([0, 15, 30, 45]))
    if i % 3 == 0:                                                             # long haul with the 787
        add_round_trip(day, 5, ("IST","JFK"), 13, 0)

# statuses: a few delayed, two cancelled
for f in flights:
    f["status"] = "Scheduled"
for f in random.sample(flights, 6):
    f["status"] = "Delayed"
cancelled = random.sample([f for f in flights if f["status"] == "Scheduled" and f["number"] not in ("EA4101","EA4102")], 2)
for f in cancelled:
    f["status"] = "Cancelled"

# constraint checks: dep != arr airport, arrival after departure, no aircraft overlap (incl. existing flights)
intervals = {}
for ac, d, a in EXISTING_FLIGHTS:
    intervals.setdefault(ac, []).append((dt.datetime.fromisoformat(d), dt.datetime.fromisoformat(a)))
for f in flights:
    assert f["frm"] != f["to"] and f["arr"] > f["dep"]
    assert AIRCRAFT[f["aircraft"]][2] == "Active"
    intervals.setdefault(f["aircraft"], []).append((f["dep"], f["arr"]))
for ac, iv in intervals.items():
    iv.sort()
    for (d1, a1), (d2, a2) in zip(iv, iv[1:]):
        assert d2 > a1, f"overlap on aircraft {ac}: {a1} / {d2}"
keys = [(f["number"], f["dep"]) for f in flights]
assert len(keys) == len(set(keys))

# ---------------------------------------------------------------- 3. passengers
FIRST_NAMES = ["Elif","Mehmet","Zeynep","Ahmet","Selin","Burak","Deniz","Ayşe","Emre","Gizem","Kerem","Nazlı",
               "Onur","Buse","Barış","Ceren","Tolga","Ece","Hakan","İpek","Merve","Can","Derya","Serkan","Pelin",
               "Murat","Esra","Kaan","Yasemin","Arda","Liam","Sofia","Lukas","Emma","Mateo","Hannah","Noah",
               "Chloe","Omar","Lina","Elena","Jonas","Clara","Marco","Anna","Leo","Maya","Daniel","Nora","Adam"]
SURNAMES = ["Kaya","Demir","Şahin","Yıldız","Aydın","Öztürk","Arslan","Çelik","Koç","Kurt","Özdemir","Erdoğan",
            "Güneş","Aksoy","Polat","Doğan","Kılıç","Yavuz","Çetin","Bulut","Carter","Rossi","Becker","Dubois",
            "García","Schmidt","Bennett","Martin","Haddad","Novak","Fischer","Moreau","Ricci","Weber","Lopez"]
TR_ASCII = str.maketrans("şŞıİçÇöÖüÜğĞéá", "sSiIcCoOuUgGea")
pairs = random.sample([(a, b) for a in FIRST_NAMES for b in SURNAMES], 320)
passengers = []
for name, surname in pairs:
    email = f"{name}.{surname}".translate(TR_ASCII).lower() + "@email.com"
    phone = "5" + "".join(random.choice("0123456789") for _ in range(9)) if random.random() < 0.85 else None
    dob = dt.date(random.randint(1955, 2006), random.randint(1, 12), random.randint(1, 28))
    passengers.append((name, surname, email, phone, dob))
emails = EXISTING_EMAILS + [p[2] for p in passengers]
assert len(emails) == len(set(emails))

# ---------------------------------------------------------------- 4. reservations, payments, tickets
METHODS = ["Credit Card", "Debit Card", "Digital Wallet", "Bank Transfer"]
bookings = []
passenger_trips = {e: [] for e in emails}
ticket_counter = 0
for f in flights:
    if f["status"] == "Cancelled":
        continue
    seats = seats_by_aircraft[f["aircraft"]]
    n = int(len(seats) * random.uniform(0.15, 0.45))
    chosen = random.sample(seats, n)
    for seat in chosen:
        # passenger without another trip at an overlapping time
        for _ in range(20):
            e = random.choice(emails)
            if all(f["arr"] < d or f["dep"] > a for d, a in passenger_trips[e]):
                break
        else:
            continue
        passenger_trips[e].append((f["dep"], f["arr"]))
        sel = "Manual" if random.random() < 0.4 else "Automatic"
        res_date = dt.datetime(2026, 11, 1, 8, 0) + dt.timedelta(minutes=random.randint(0, 29 * 24 * 60 - 1))
        res_date = res_date.replace(second=0)
        amount = f["price"] + (SEAT_FEE if sel == "Manual" else 0)
        pay_date = res_date + dt.timedelta(minutes=random.randint(2, 15))
        roll = random.random()
        if roll < 0.04:
            res_status, pay_status, ticket = "Pending", "Pending", None
        elif roll < 0.07:
            res_status, pay_status, ticket = "Cancelled", "Failed", None
        else:
            ticket_counter += 1
            res_status, pay_status, ticket = "Confirmed", "Successful", f"EA-2026-{900000 + ticket_counter}"
        bookings.append(dict(email=e, number=f["number"], dep=f["dep"], seat=seat, res_date=res_date,
                             res_status=res_status, sel=sel, amount=amount, pay_date=pay_date,
                             method=random.choice(METHODS), pay_status=pay_status, ticket=ticket,
                             ticket_date=pay_date + dt.timedelta(minutes=5)))

# one active reservation per seat per flight, and occupancy <= capacity
seen = set()
for b in bookings:
    k = (b["number"], b["dep"], b["seat"])
    assert k not in seen
    seen.add(k)

# ---------------------------------------------------------------- write SQL
def q(v):
    if v is None:
        return "NULL"
    if isinstance(v, (int, float)):
        return f"{v:.2f}" if isinstance(v, float) else str(v)
    if isinstance(v, dt.datetime):
        return f"'{v:%Y-%m-%d %H:%M:%S}'"
    if isinstance(v, dt.date):
        return f"'{v:%Y-%m-%d}'"
    return "'" + str(v).replace("'", "''") + "'"

def chunks(lst, size=400):
    for i in range(0, len(lst), size):
        yield lst[i:i + size]

AIRPORT_ID = {"IST":1,"SAW":2,"HAM":3,"MAD":4,"PSA":5,"AMS":6,"ORY":7,"ADB":8,"JFK":9,"LHR":10,"ATH":11,"DXB":12}
lines = []
w = lines.append
w("-- 06: Extra demo data for the Streamlit interface (NOT part of the Phase 2 / Phase 3 reports)")
w("-- Run once, after 01, 02 and 03. To go back to the original data:")
w("--   DROP DATABASE airline_reservation_db;  then run 01, 02 and 03 again.")
w(f"-- Adds: {len(seat_rows)} seats, {len(flights)} flights (5 Dec 2026 - 30 Jan 2027), "
  f"{len(passengers)} passengers, {len(bookings)} reservations.")
w("USE airline_reservation_db;")
w("")
w("-- 1. Seats: complete the cabin of every aircraft (existing seats are kept)")
for part in chunks(seat_rows):
    w("INSERT IGNORE INTO Seats (AircraftID, SeatNumber, SeatClass, SeatType, SelectionFee) VALUES")
    w(",\n".join(f"({ac}, {q(n)}, {q(cl)}, {q(t)}, {SEAT_FEE}.00)" for ac, n, cl, t in part) + ";")
    w("")
w("-- 2. Flights")
w("INSERT INTO Flights (FlightNumber, AircraftID, DepartureAirportID, ArrivalAirportID, DepartureDateTime, ArrivalDateTime, BasePrice, FlightStatus) VALUES")
w(",\n".join(f"({q(f['number'])}, {f['aircraft']}, {AIRPORT_ID[f['frm']]}, {AIRPORT_ID[f['to']]}, {q(f['dep'])}, {q(f['arr'])}, {f['price']}.00, {q(f['status'])})"
             for f in sorted(flights, key=lambda x: x["dep"])) + ";")
w("")
w("-- 3. Passengers")
w("INSERT IGNORE INTO Passengers (Name, Surname, Email, Phone, DateOfBirth) VALUES")
w(",\n".join(f"({q(a)}, {q(b)}, {q(c)}, {q(d)}, {q(e)})" for a, b, c, d, e in passengers) + ";")
w("")
w("-- 4. Reservations, payments and tickets")
w("-- The bookings are first written to a temporary table, then copied to the real tables")
w("-- with joins, so the correct PassengerID, FlightID, SeatID and ReservationID are used.")
w("DROP TEMPORARY TABLE IF EXISTS demo_bookings;")
w("CREATE TEMPORARY TABLE demo_bookings (")
w("    Email VARCHAR(100), FlightNumber VARCHAR(20), DepartureDateTime DATETIME, SeatNumber VARCHAR(10),")
w("    ReservationDate DATETIME, ReservationStatus VARCHAR(20), SeatSelectionType VARCHAR(20),")
w("    Amount DECIMAL(10,2), PaymentDate DATETIME, PaymentMethod VARCHAR(30), PaymentStatus VARCHAR(20),")
w("    TicketNumber VARCHAR(30), IssueDate DATETIME")
w(");")
w("")
for part in chunks(bookings):
    w("INSERT INTO demo_bookings VALUES")
    w(",\n".join(
        f"({q(b['email'])}, {q(b['number'])}, {q(b['dep'])}, {q(b['seat'])}, {q(b['res_date'])}, {q(b['res_status'])}, "
        f"{q(b['sel'])}, {b['amount']}.00, {q(b['pay_date'])}, {q(b['method'])}, {q(b['pay_status'])}, "
        f"{q(b['ticket'])}, {q(b['ticket_date'] if b['ticket'] else None)})" for b in part) + ";")
    w("")
w("""INSERT INTO Reservations (PassengerID, FlightID, SeatID, ReservationDate, ReservationStatus, SeatSelectionType)
SELECT p.PassengerID, f.FlightID, s.SeatID, d.ReservationDate, d.ReservationStatus, d.SeatSelectionType
FROM demo_bookings AS d
INNER JOIN Passengers AS p ON p.Email = d.Email
INNER JOIN Flights AS f ON f.FlightNumber = d.FlightNumber AND f.DepartureDateTime = d.DepartureDateTime
INNER JOIN Seats AS s ON s.AircraftID = f.AircraftID AND s.SeatNumber = d.SeatNumber
ORDER BY d.ReservationDate;

INSERT INTO Payments (ReservationID, Amount, PaymentDate, PaymentMethod, PaymentStatus)
SELECT r.ReservationID, d.Amount, d.PaymentDate, d.PaymentMethod, d.PaymentStatus
FROM demo_bookings AS d
INNER JOIN Passengers AS p ON p.Email = d.Email
INNER JOIN Flights AS f ON f.FlightNumber = d.FlightNumber AND f.DepartureDateTime = d.DepartureDateTime
INNER JOIN Seats AS s ON s.AircraftID = f.AircraftID AND s.SeatNumber = d.SeatNumber
INNER JOIN Reservations AS r ON r.PassengerID = p.PassengerID AND r.FlightID = f.FlightID
                            AND r.SeatID = s.SeatID AND r.ReservationDate = d.ReservationDate;

INSERT INTO Tickets (ReservationID, TicketNumber, IssueDate, FareAmount, TicketStatus)
SELECT r.ReservationID, d.TicketNumber, d.IssueDate, d.Amount, 'Issued'
FROM demo_bookings AS d
INNER JOIN Passengers AS p ON p.Email = d.Email
INNER JOIN Flights AS f ON f.FlightNumber = d.FlightNumber AND f.DepartureDateTime = d.DepartureDateTime
INNER JOIN Seats AS s ON s.AircraftID = f.AircraftID AND s.SeatNumber = d.SeatNumber
INNER JOIN Reservations AS r ON r.PassengerID = p.PassengerID AND r.FlightID = f.FlightID
                            AND r.SeatID = s.SeatID AND r.ReservationDate = d.ReservationDate
WHERE d.TicketNumber IS NOT NULL;

DROP TEMPORARY TABLE demo_bookings;

-- Check
SELECT COUNT(*) AS total_seats FROM Seats;
SELECT COUNT(*) AS total_flights FROM Flights;
SELECT COUNT(*) AS total_passengers FROM Passengers;
SELECT COUNT(*) AS total_reservations FROM Reservations;""")

open(OUT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(f"seats {len(seat_rows)}  flights {len(flights)}  passengers {len(passengers)}  bookings {len(bookings)}"
      f"  confirmed {sum(b['ticket'] is not None for b in bookings)}")
print("cancelled flights:", [(f['number'], f['dep'].date()) for f in cancelled])
import os
import json
import sqlite3
import secrets
from datetime import datetime
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, HTTPException, Request, Query, Header
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

DB_PATH = os.path.join(os.path.dirname(__file__), "cases.db")
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")

# Admin Security Settings
ADMIN_PIN = os.environ.get("ADMIN_PIN", "8888")
VALID_ADMIN_TOKENS = set(["cold_dossier_master_key_8888"])

app = FastAPI(title="The Cold Dossier - True Crime Chronicles", version="3.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS cases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        case_code TEXT UNIQUE,
        title TEXT NOT NULL,
        excerpt TEXT NOT NULL,
        content TEXT NOT NULL,
        category TEXT NOT NULL,
        intensity_level INTEGER DEFAULT 4,
        read_time INTEGER DEFAULT 5,
        author TEXT DEFAULT 'Senior Cold Case Profiler',
        banner_url TEXT,
        status TEXT DEFAULT 'PUBLISHED',
        views INTEGER DEFAULT 0,
        likes INTEGER DEFAULT 0,
        timeline_json TEXT DEFAULT '[]',
        evidence_json TEXT DEFAULT '[]',
        poll_question TEXT DEFAULT 'In your theory, who was the real mastermind?',
        poll_options_json TEXT DEFAULT '[]',
        created_at TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS comments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        case_id INTEGER NOT NULL,
        author TEXT NOT NULL,
        comment TEXT NOT NULL,
        theory_vote TEXT,
        likes INTEGER DEFAULT 0,
        created_at TEXT,
        FOREIGN KEY(case_id) REFERENCES cases(id) ON DELETE CASCADE
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS case_tips (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        case_title TEXT NOT NULL,
        location_year TEXT,
        details TEXT NOT NULL,
        links TEXT,
        submitter TEXT DEFAULT 'Anonymous Sleuth',
        email TEXT,
        status TEXT DEFAULT 'PENDING',
        created_at TEXT
    )
    """)
    conn.commit()

    # Seed cases if empty
    cur.execute("SELECT COUNT(*) as cnt FROM cases")
    count = cur.fetchone()["cnt"]
    if count == 0:
        seed_sample_cases(conn)

    # Seed tips if empty
    cur.execute("SELECT COUNT(*) as cnt FROM case_tips")
    tip_count = cur.fetchone()["cnt"]
    if tip_count == 0:
        seed_sample_tips(conn)

    conn.close()

def seed_sample_tips(conn):
    cur = conn.cursor()
    sample_tips = [
        {
            "case_title": "The Disappearance of Maura Murray",
            "location_year": "Haverhill, New Hampshire (2004)",
            "details": "College student crashed her Saturn into a snowbank on Route 112. A passing bus driver offered help; she declined. By the time police arrived 7 minutes later, she had completely vanished into the freezing White Mountains with no footprints leaving the roadway.",
            "links": "https://en.wikipedia.org/wiki/Disappearance_of_Maura_Murray",
            "submitter": "Investigator_Dave91",
            "email": "dave.investigates@gmail.com",
            "created_at": "2026-11-26 12:15:00"
        },
        {
            "case_code": "TIP-02",
            "case_title": "The Hinterkaifeck Farmstead Murders",
            "location_year": "Bavaria, Germany (1922)",
            "details": "Footprints in the snow leading TO the family farmhouse attic, but none leading away. Six victims lured into the barn one by one over several days. The killer fed the farm animals and stayed in the house before vanishing.",
            "links": "https://en.wikipedia.org/wiki/Hinterkaifeck_murders",
            "submitter": "MysteryLover_Boston",
            "email": "sarah.boston.truecrime@outlook.com",
            "created_at": "2026-11-26 14:30:00"
        }
    ]
    for t in sample_tips:
        cur.execute("""
        INSERT INTO case_tips (case_title, location_year, details, links, submitter, email, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, 'PENDING', ?)
        """, (t["case_title"], t["location_year"], t["details"], t.get("links", ""), t["submitter"], t.get("email", ""), t["created_at"]))
    conn.commit()

def seed_sample_cases(conn):
    cur = conn.cursor()
    seed_json_path = os.path.join(BASE_DIR, "seed_cases.json")
    if os.path.exists(seed_json_path):
        with open(seed_json_path, "r", encoding="utf-8") as f:
            samples = json.load(f)
            for c in samples:
                cur.execute("""
                INSERT INTO cases (case_code, title, excerpt, content, category, intensity_level, read_time, author, banner_url, timeline_json, evidence_json, poll_question, poll_options_json, views, likes, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 3500, 520, datetime('now'))
                """, (
                    c["case_code"], c["title"], c["excerpt"], c["content"], c["category"],
                    c["intensity_level"], c["read_time"], c["author"], c["banner_url"],
                    json.dumps(c.get("timeline", [])), json.dumps(c.get("evidence", [])),
                    c.get("poll_question", "What is Your Prime Theory?"), json.dumps(c.get("poll_options", []))
                ))
            conn.commit()
            return

    samples = [
        {
            "case_code": "CASE-ZD-1969",
            "title": "The Zodiac Killer: 5 Decades of Blood-Stained Ciphers Mocking the FBI",
            "excerpt": "Taunting letters, cryptograms, and random slaughter in Northern California. Fifty years later, the identity of America's most elusive phantom killer remains the ultimate unsolved mystery.",
            "category": "Most Notorious",
            "intensity_level": 5,
            "read_time": 6,
            "author": "Forensic Bureau Files",
            "banner_url": "https://images.unsplash.com/photo-1509198397868-475647b2a1e5?auto=format&fit=crop&w=1200&q=80",
            "timeline_json": json.dumps([
                {"time": "Dec 20, 1968", "event": "High school sweethearts David Faraday & Betty Lou Jensen shot at Lake Herman Road."},
                {"time": "July 4, 1969", "event": "Shooting at Blue Rock Springs. The killer calls Vallejo Police from a public phone booth."},
                {"time": "Aug 1, 1969", "event": "Three cipher letters sent to the San Francisco Chronicle, Examiner, and Vallejo Times-Herald."},
                {"time": "Oct 11, 1969", "event": "Cab driver Paul Stine shot in Presidio Heights. Killer sends bloodied shirt scrap as proof."},
                {"time": "Dec 2020", "event": "International codebreakers crack the 340-character cipher (Z340) after 51 years of silence."}
            ], ensure_ascii=False),
            "evidence_json": json.dumps([
                {"title": "The Z340 Cryptogram", "desc": "340 complex cryptographic symbols containing astrological glyphs and mirrored letters.", "classified": True},
                {"title": "Blood-Soaked Swatch of Shirt", "desc": "Torn from cabbie Paul Stine's body and mailed directly to the San Francisco Chronicle.", "classified": True},
                {"title": "Wing Walker Boot Prints (Size 10½)", "desc": "Recovered from Lake Berryessa crime scene; military-issue footwear.", "classified": False}
            ], ensure_ascii=False),
            "poll_question": "Based on the evidence, who is your prime suspect?",
            "poll_options_json": json.dumps([
                {"name": "Arthur Leigh Allen (Vallejo Police primary suspect)", "votes": 1420},
                {"name": "Gary Francis Poste (The Case Breakers civilian theory)", "votes": 890},
                {"name": "An unknown military cryptographer never flagged", "votes": 1780},
                {"name": "A multi-person hoax and copycat collusion", "votes": 340}
            ], ensure_ascii=False),
            "content": """
### The Lovers' Lane Ambush

On a freezing December night in 1968, 17-year-old David Faraday and 16-year-old Betty Lou Jensen parked on a quiet lovers' lane near Lake Herman Road in Vallejo, California. It was their first official date.

Out of the pitch-black shadows, headlights crept up behind them. Within seconds, a stranger approached on foot and fired without warning or provocation. When deputies arrived, Betty Lou was found lifeless thirty feet from the car, and David lay mortally wounded. No robbery. No motive. Pure, cold-blooded execution.

### "Dear Editor, This is the Zodiac Speaking..."

Seven months later, another young couple was ambushed at Blue Rock Springs Park. Forty minutes after the gunshots shattered the night, the Vallejo police dispatcher answered a chilling call from a public phone booth:

> *"I want to report a double murder... I also did those kids over at Lake Herman Road last year. Goodbye."*

On August 1, 1969, three near-identical letters arrived at the newsrooms of the *San Francisco Chronicle*, *San Francisco Examiner*, and *Vallejo Times-Herald*. The sender introduced himself with the words that would haunt American pop culture for over half a century: **"Dear Editor, This is the Zodiac speaking..."**

Accompanying each letter was a 408-symbol cipher (Z408). The killer demanded all three parts be printed on page one by Friday afternoon, threatening: *"If you do not print this cipher, I will go on a kill rampage Friday night... I will cruise around and pick off lone people."*

### Cracking the 51-Year Z340 Cipher

The Zodiac wasn't just a brutal predator; he was a master manipulator of the mass media. He fed off public panic, mocking FBI profilers and detective chiefs with taunts of school bus bombings and twisted rhymes.

For over 50 years, his second major cryptogram—the **Z340**—resisted decryption by the FBI, NSA, and civilian supercomputers worldwide. Finally, in December 2020, an international team consisting of software architect David Oranchak (US), programmer Jarl Van Eycke (Belgium), and mathematician Sam Blake (Australia) shattered the encryption using specialized computational algorithms:

> *"I HOPE YOU ARE HAVING LOTS OF FUN IN TRYING TO CATCH ME... I AM NOT AFRAID OF THE GAS CHAMBER BECAUSE IT WILL SEND ME TO PARADICE ALL THE SOONER BECAUSE I NOW HAVE ENOUGH SLAVES TO WORK FOR ME..."*

Despite decoding the message, the true identity of the monster behind the circle-cross insignia remains locked in the shadows of the San Francisco fog. The case file remains officially active, a chilling testament to America's most elusive unsolved killer.
            """,
            "created_at": "2026-11-20 14:30:00"
        },
        {
            "case_code": "CASE-BD-1947",
            "title": "The Black Dahlia: Hollywood's Most Haunting Unsolved Homicide",
            "excerpt": "A 22-year-old aspiring actress severed cleanly in two at the waist, scrubbed of blood, and left in a vacant Los Angeles lot. The grotesque Glasgow smile and a taunting killer who mailed her belongings to reporters.",
            "category": "Classic Cases",
            "intensity_level": 5,
            "read_time": 6,
            "author": "LAPD Homicide Archive",
            "banner_url": "https://images.unsplash.com/photo-1518709268805-4e9042af9f23?auto=format&fit=crop&w=1200&q=80",
            "timeline_json": json.dumps([
                {"time": "Jan 9, 1947", "event": "Elizabeth Short last seen alive in the lobby of the Biltmore Hotel in downtown Los Angeles."},
                {"time": "Jan 15, 1947", "event": "Local resident Betty Bersinger discovers the severed body in a vacant Leimert Park lot."},
                {"time": "Jan 23, 1947", "event": "Killer phones the editor of the Los Angeles Examiner, offering to mail Short's personal effects."},
                {"time": "Present Day", "event": "Over 500 people have confessed, yet LAPD has never made a single official arrest."}
            ], ensure_ascii=False),
            "evidence_json": json.dumps([
                {"title": "Surgical Hemicorporectomy Cut", "desc": "Clean bisection between the 2nd and 3rd lumbar vertebrae executed with medical precision.", "classified": True},
                {"title": "Gasoline-Washed Cardboard Parcel", "desc": "Contained Elizabeth's address book and birth certificate, scrubbed clean of fingerprints with gasoline.", "classified": True},
                {"title": "The Glasgow Smile", "desc": "Facial lacerations cut from the corners of the lips extending 3 inches toward the ears.", "classified": True}
            ], ensure_ascii=False),
            "poll_question": "Who stands out as the most plausible suspect in LAPD records?",
            "poll_options_json": json.dumps([
                {"name": "Dr. George Hodel (Prominent physician accused by his detective son)", "votes": 2150},
                {"name": "Leslie Dillon (Writer with deep knowledge of medical bisection)", "votes": 640},
                {"name": "Mark Hansen (Nightclub owner with unrequited infatuation)", "votes": 480},
                {"name": "An unidentified sadist never captured in police files", "votes": 910}
            ], ensure_ascii=False),
            "content": """
### The Mannequin in the Weeds

On the sunny morning of January 15, 1947, Betty Bersinger was pushing her three-year-old daughter in a stroller down South Norton Avenue in the suburban Leimert Park neighborhood of Los Angeles. Glancing into the tall grass of a vacant lot, she noticed what looked like a discarded, broken store mannequin.

Drawing closer, she screamed in horror. It was no mannequin. 

It was the naked corpse of a young woman, severed completely in two at the waist, drained of every drop of blood, and meticulously scrubbed clean before being posed on the dry grass. The victim was quickly identified via FBI soundphoto fingerprint transmission as 22-year-old Elizabeth Short, nicknamed **The Black Dahlia** by local soda fountain patrons for her sheer black clothing and raven hair.

### The Surgical Precision and the Glasgow Smile

What unnerved the hardened detectives of the LAPD was the clinical, butcher-like precision with which the perpetrator worked:
* The body had been sliced completely in half by a procedure known in surgical textbooks as a **hemicorporectomy**—transected cleanly through the intervertebral disc between lumbar vertebrae 2 and 3 without puncturing the bowel. This required intimate anatomical training.
* Carved into her face from the corners of her mouth toward her ears was a grotesque 3-inch laceration known as a *Glasgow smile*.
* Not a single drop of blood stained the weeds where she lay. She had been tortured, slain, and washed down in an unknown bathtub or surgical suite 24 to 48 hours prior.

### The Killer Mails the Dahlia's Secrets

Eight days into the frantic manhunt, the editor of the *Los Angeles Examiner*, James Richardson, received an unexpected telephone call:

> *"The LAPD is full of amateurs. I'm going to send you some souvenirs to prove I'm the guy who clipped the Black Dahlia."*

The following morning, postal workers intercepted a heavy cardboard parcel addressed to the newspaper. Inside lay Elizabeth Short's birth certificate, social security card, photographs, and address book with several pages neatly torn out. The entire box and its contents had been wiped down with gasoline to destroy any trace of latent fingerprints.

The case spawned one of the most obsessive criminal investigations in California history. More than 150 investigators were assigned to the case, and over 500 individuals submitted false confessions over the decades. Chief among the suspects was Dr. George Hodel—a brilliant yet perverse Hollywood doctor whose bizarre Mayan-revival mansion hosted hedonistic salons. Yet, eighty years later, the shadow over Norton Avenue has never cleared.
            """,
            "created_at": "2026-11-22 09:15:00"
        },
        {
            "case_code": "CASE-DB-1971",
            "title": "D.B. Cooper: The Skyjacker Who Leapt Into the Pacific Northwest Void",
            "excerpt": "A calm gentleman in a dark suit, sunglasses, and clip-on tie hijacks a Boeing 727, demands $200,000 in cash, and parachutes out the aft stairs into a freezing thunderstorm over Washington state.",
            "category": "Most Notorious",
            "intensity_level": 4,
            "read_time": 5,
            "author": "Federal Bureau Cold Files",
            "banner_url": "https://images.unsplash.com/photo-1541872703-74c5e44368f9?auto=format&fit=crop&w=1200&q=80",
            "timeline_json": json.dumps([
                {"time": "Nov 24, 1971 (2:50 PM)", "event": "Man identifying as Dan Cooper boards Northwest Orient Flight 305 at Portland International Airport."},
                {"time": "3:07 PM", "event": "Hands flight attendant Florence Schaffner a note: 'I have a bomb in my briefcase.'"},
                {"time": "5:40 PM", "event": "Plane lands in Seattle; Cooper exchanges 36 passengers for $200,000 cash and 4 parachutes."},
                {"time": "8:13 PM", "event": "Aft airstairs deployed mid-flight; Cooper parachutes into a blinding storm at 10,000 feet."},
                {"time": "Feb 1980", "event": "8-year-old boy unearths $5,800 of Cooper's bundled ransom cash on Tina Rock beach near Vancouver, WA."}
            ], ensure_ascii=False),
            "evidence_json": json.dumps([
                {"title": "Black JCPenney Clip-On Tie", "desc": "Left on seat 18C; electron microscope later revealed rare pure titanium particles.", "classified": True},
                {"title": "Three Bundles of $20 Bills", "desc": "Found partially degraded in beach sand; serial numbers matched the Seattle ransom bank list.", "classified": True},
                {"title": "Boeing 727 Aft Airstairs Pressure Bump", "desc": "Cockpit crew felt a distinct upward jolt at 8:13 PM indicating the tail weight released.", "classified": False}
            ], ensure_ascii=False),
            "poll_question": "What was the ultimate fate of D.B. Cooper after the jump?",
            "poll_options_json": json.dumps([
                {"name": "Died on impact in the dense fir forests of Mount St. Helens", "votes": 1820},
                {"name": "Survived, walked to a secondary getaway car, and lived undetected", "votes": 2450},
                {"name": "Richard McCoy Jr. (hijacked another plane 5 months later)", "votes": 730},
                {"name": "Robert Rackstraw (decorated Vietnam veteran paratrooper)", "votes": 1150}
            ], ensure_ascii=False),
            "content": """
### The Gentleman in Seat 18C

On the afternoon before Thanksgiving, November 24, 1971, a man carrying an unremarkable dark attaché case walked up to the Northwest Orient Airlines counter at Portland International Airport. He paid $20 cash for a one-way ticket to Seattle under the alias **Dan Cooper**.

He wore a dark raincoat over a lightweight business suit, a crisp white shirt, a black clip-on tie with a mother-of-pearl pin, and dark sunglasses. To the flight crew, he looked like any mid-level corporate executive heading home for the holidays. He ordered a bourbon and soda and lit a cigarette.

Shortly after takeoff, he pressed a folded slip of paper into the hand of flight attendant Florence Schaffner. Thinking he was passing his phone number, she slipped it into her purse. Cooper leaned toward her and whispered calmly:

> *"Miss, you'd better look at that note. I have a bomb."*

Schaffner opened the note. Written in neat felt-pen capital letters was a terrifying mandate: **$200,000 in negotiable US twenty-dollar bills and four parachutes (two main, two reserve).** He cracked open his briefcase just enough for her to glimpse eight red cylinders wired to a battery pack.

### The Reno Escape and the Airstairs Plunge

Upon touching down at Seattle-Tacoma Airport, Cooper permitted all 36 passengers to walk free in exchange for the knapsack of currency and the parachutes. He ordered the aircraft refueled and instructed the pilot to fly toward Reno, Nevada, at the lowest possible speed—under 150 knots—and below 10,000 feet with the cabin unpressurized.

Crucially, Cooper chose the **Boeing 727**, the only commercial jet equipped with a rear ventral "airstair" door that could be lowered in mid-air.

Somewhere between Seattle and Reno, over the rugged, pitch-black fir wilderness of southwestern Washington state, the pilots felt an upward pressure tremor in the tail. The ambient temperature outside was **minus 7 degrees Fahrenheit**, with wind chills below minus 50, driving torrential rain and cloud cover down to zero visibility.

Dan Cooper had lowered the aft stairs and stepped out into the freezing midnight void.

### The Titanium Clues and the Tina Bar Discovery

A massive military and FBI dragnet codenamed **NORJAK** (Northwest Hijacking) combed the mountainous terrain on foot and helicopter for months. Not a footprint, shred of parachute silk, or trace of clothing was ever discovered.

Then, nine years later in 1980, an eight-year-old boy digging in the sand at Tina Bar along the Columbia River unearthed three deteriorating packets containing $5,800 of the ransom cash, still held together by rotting rubber bands. The serial numbers matched the FBI master list.

Fifty years later, electron microscopy on the tie Cooper left behind detected microscopic traces of **pure titanium and antimony**—metals used almost exclusively in high-tech Boeing chemical manufacturing plants in 1971. In 2016, the FBI officially suspended its active investigation, closing the book on the only unsolved skyjacking in commercial aviation history.
            """,
            "created_at": "2026-11-23 16:45:00"
        },
        {
            "case_code": "CASE-DY-1959",
            "title": "The Dyatlov Pass Incident: 9 Hikers, Slashed Tents, and the Frozen Nightmare",
            "excerpt": "Tents cut open from the inside. Nine experienced mountaineers fleeing barefoot into minus-30-degree blizzard conditions. Autopsies revealed inexplicable blunt force trauma equivalent to high-velocity car crashes.",
            "category": "Classic Cases",
            "intensity_level": 5,
            "read_time": 7,
            "author": "Historical Cryptid & Forensic Bureau",
            "banner_url": "https://images.unsplash.com/photo-1483921020237-2ff51e8e4b22?auto=format&fit=crop&w=1200&q=80",
            "timeline_json": json.dumps([
                {"time": "Jan 23, 1959", "event": "Dyatlov expedition departs for the northern Ural Mountains."},
                {"time": "Feb 1, 1959", "event": "Group pitches tent on the eastern slope of Kholat Syakhl ('Dead Mountain')."},
                {"time": "Feb 26, 1959", "event": "Rescue party finds the abandoned tent sliced open from the interior; coats and boots left behind."},
                {"time": "May 1959", "event": "Final bodies recovered from ravine; severe internal fractures found with no external bruising."}
            ], ensure_ascii=False),
            "evidence_json": json.dumps([
                {"title": "Internal Knife Slashes in Tent", "desc": "Forensic lab confirmed cuts were made from INSIDE the canvas, signaling frantic escape.", "classified": True},
                {"title": "Radioactive Clothing Samples", "desc": "High concentrations of beta radiation detected on garments worn by Krivonischenko and Kolesvatov.", "classified": True},
                {"title": "Crushed Ribcages Without Soft-Tissue Damage", "desc": "Incredible force applied across thoracic cavities without external dermal contusion.", "classified": False}
            ], ensure_ascii=False),
            "poll_question": "What do you consider the most compelling theory behind the Dyatlov tragedy?",
            "poll_options_json": json.dumps([
                {"name": "Slab Avalanche / Snow slide compaction pushing them out", "votes": 1650},
                {"name": "Soviet Military secret weapons testing / Parachute mine explosion", "votes": 2340},
                {"name": "Infrasound induced by Karman vortex wind loops causing madness", "votes": 980},
                {"name": "Violent encounter with Mansi hunters or unknown cryptid", "votes": 310}
            ], ensure_ascii=False),
            "content": """
### Journey into Dead Mountain

In late January 1959, ten elite ski-hikers from Ural Polytechnic Institute, led by charismatic 23-year-old radio engineering student Igor Dyatlov, embarked on an ambitious winter trek across the remote northern Ural Mountains. 

One hiker, Yuri Yudin, fell ill with rheumatoid complications and turned back on January 28. His emotional farewell handshake would inadvertently make him the sole survivor of the doomed expedition.

By February 1, the remaining nine set camp on the snow-swept slopes of **Kholat Syakhl**—a foreboding peak whose name translates in the indigenous Mansi tongue to *"Dead Mountain"*. It was the last time any of them were seen alive.

### The Terrifying Scene in the Snow

When the expedition failed to send their expected telegram by mid-February, military planes, helicopters, and Siberian search squads mobilized. On February 26, rescuers discovered the lonely, collapsed tent.

The scene chilled the searchers to the bone:
* The tent had been **violently slashed open with knives from the inside**.
* Parkas, thermal sweaters, boots, food provisions, and cameras were neatly stowed inside.
* Barefoot footprints and sock-clad tracks in the snow led down the mountain slope toward a dense pine forest a mile away.

Why would nine battle-hardened winter survivors willingly destroy their only shelter to flee into a blinding blizzard at **minus 30 degrees Fahrenheit** wearing only long underwear?

### The Forensic Impossibility

Over the following months, the bodies were uncovered in disturbing states:
1. Two bodies were discovered beneath a towering cedar tree near the remnants of a tiny campfire; their bare hands were shredded, and high branches 15 feet up were snapped, indicating desperate attempts to climb and scan the darkness.
2. Dyatlov and two others were found along the path leading back toward the tent, frozen mid-crawl as if attempting to return to their clothes.
3. In May, melting snow exposed the remaining four hikers in a ravine 75 meters deeper in the woods. Their autopsies sparked international astonishment: Nicolai Thibeaux-Brignolle had suffered a catastrophic skull fracture; Lyudmila Dubinina and Semyon Zolotaryov had multiple ribs fractured so severely their chest cavities collapsed into their vital organs.

Crucially, chief medical examiner Dr. Boris Vozrozhdenny documented **no external contusions or skin abrasions**. The trauma was identical to that of an extreme shockwave or high-speed car crash. Compounding the enigma, several garments tested positive for elevated beta radiation, and witnesses at nearby settlements reported seeing eerie orange glowing orbs drifting across the mountain ridge that night.

The Soviet authorities abruptly classified the files in 1959, concluding the deaths were caused by an *"elemental force which the hikers were unable to overcome."* Decades later, Dyatlov Pass remains one of history's most terrifying open questions.
            """,
            "created_at": "2026-11-24 18:20:00"
        },
        {
            "case_code": "CASE-PH-1957",
            "title": "The Boy in the Box: How DNA Solved Philadelphia's 65-Year Cold Case",
            "excerpt": "A battered four-year-old boy discovered in a JC Penney bassinet box in a Fox Chase briar patch. Decades of flyers, false leads, and the modern genetic genealogy breakthrough that finally gave him a name: Joseph Augustus Zarelli.",
            "category": "Latest News",
            "intensity_level": 4,
            "read_time": 5,
            "author": "Philadelphia Cold Case Unit",
            "banner_url": "https://images.unsplash.com/photo-1451187580459-43490279c0fa?auto=format&fit=crop&w=1200&q=80",
            "timeline_json": json.dumps([
                {"time": "Feb 25, 1957", "event": "College student checks muskrat traps off Susquehanna Road and discovers the cardboard bassinet box."},
                {"time": "March 1957", "event": "400,000 flyers depicting the boy's face are mailed with gas and electric bills across Pennsylvania."},
                {"time": "1998", "event": "Body exhumed to extract DNA for mitochondrial analysis."},
                {"time": "Dec 8, 2022", "event": "Philadelphia Police Commissioner formally announces the boy's real identity: Joseph Augustus Zarelli."}
            ], ensure_ascii=False),
            "evidence_json": json.dumps([
                {"title": "JC Penney Co. Bassinet Box", "desc": "Stenciled with serial number 2806-S; traced to 12 retail sales in Upper Darby.", "classified": False},
                {"title": "Faded Flannel Blanket", "desc": "Cheap cotton blanket with green-and-white diamond pattern wrapped around the child.", "classified": False},
                {"title": "Forensic Genetic Genealogy Tree", "desc": "Mapped second cousins on both maternal and paternal bloodlines to identify the exact child.", "classified": True}
            ], ensure_ascii=False),
            "poll_question": "What was the greatest obstacle in solving child identification before DNA genealogy?",
            "poll_options_json": json.dumps([
                {"name": "Lack of centralized national birth and footprint databases", "votes": 980},
                {"name": "Family secrecy and domestic foster custody off the record", "votes": 1420},
                {"name": "Severe degradation of evidence over 60+ winters", "votes": 650}
            ], ensure_ascii=False),
            "content": """
### The Discovery in the Briar Patch

On February 25, 1957, a college student was trekking through a trash-strewn thicket of woods in the Fox Chase section of northeastern Philadelphia to inspect small-game traps. Hidden among the briars, he noticed an intact cardboard box that once held an infant's bassinet from JC Penney.

Peeking inside, he froze. Wrapped loosely in a cheap flannel blanket lay the nude body of a bruised, malnourished little boy, between three and seven years of age.

Police rushed to the scene. The boy's fingernails and toenails had been carefully trimmed; his chestnut hair had recently been crudely shorn down to the scalp, with strands of hair still clinging to his small shoulders. He weighed just thirty pounds, bore surgical scars on his ankle and groin, and showed evidence of chronic abuse.

### "America's Unknown Child"

The case struck a raw nerve across the nation. Philadelphia homicide detectives took the extraordinary step of photographing the child's cleaned face and printing **400,000 flyers**, which were mailed out with every domestic gas bill across Pennsylvania. Posters were taped to post offices, train stations, and courthouse walls.

Over the next six decades:
* Hundreds of thousands of tips were investigated across the globe.
* Every infant birth record in the tri-state area between 1949 and 1954 was cross-referenced.
* The boy was laid to rest at Ivy Hill Cemetery under a headstone reading: **"Heavenly Father, Bless This Unknown Boy."**

Generations of Philadelphia homicide detectives retired with the boy's portrait hanging above their desks, refusing to let the nameless victim fade into obscurity.

### The 2022 DNA Miracle: Joseph Augustus Zarelli

In 2019, modern forensic investigators exhumed the child's remains once more, securing viable bone fragments. World-renowned forensic genealogist Dr. Colleen Fitzpatrick and her team at Identifinders International harnessed cutting-edge whole-genome sequencing to extract genealogical data.

Tracing the DNA matches down family branches on both the mother's and father's sides, investigators arrived at a prominent West Philadelphia family.

On **December 8, 2022**, in an emotional press conference carried live nationwide, Philadelphia Police Commissioner Danielle Outlaw stepped to the podium to announce the breakthrough sixty-five years in the making:

> *"The boy in the box has a name. His name was **Joseph Augustus Zarelli**, born January 13, 1953."*

While Joseph finally reclaimed his identity and his headstone was replaced with his true name, the homicide investigation remains open. Detectives are now pursuing who took the life of little Joseph, proving that in cold case justice, time does not grant immunity.
            """,
            "created_at": "2026-11-25 11:00:00"
        }
    ]

    for s in samples:
        cur.execute("""
        INSERT INTO cases (
            case_code, title, excerpt, content, category, intensity_level,
            read_time, author, banner_url, timeline_json, evidence_json,
            poll_question, poll_options_json, created_at, views, likes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            s["case_code"], s["title"], s["excerpt"], s["content"], s["category"],
            s["intensity_level"], s["read_time"], s["author"], s["banner_url"],
            s["timeline_json"], s["evidence_json"], s["poll_question"],
            s["poll_options_json"], s["created_at"],
            int(s.get("read_time", 5)) * 620,
            int(s.get("intensity_level", 4)) * 95
        ))
    conn.commit()

init_db()

# Models
class NewCasePayload(BaseModel):
    title: str
    excerpt: str
    content: str
    category: str
    intensity_level: int = 4
    read_time: int = 5
    author: Optional[str] = "Cold Case Detective"
    banner_url: Optional[str] = ""
    case_code: Optional[str] = ""
    timeline: Optional[List[Dict[str, str]]] = []
    evidence: Optional[List[Dict[str, Any]]] = []
    poll_question: Optional[str] = "What is your theory on this case?"
    poll_options: Optional[List[Dict[str, Any]]] = []

class CommentPayload(BaseModel):
    author: str
    comment: str
    theory_vote: Optional[str] = None

class CaseTipPayload(BaseModel):
    case_title: str
    location_year: Optional[str] = ""
    details: str
    links: Optional[str] = ""
    submitter: Optional[str] = "Anonymous Sleuth"
    email: Optional[str] = ""

class AdminLoginPayload(BaseModel):
    pin: str

def verify_admin(x_admin_token: Optional[str] = Header(None)):
    if not x_admin_token or x_admin_token not in VALID_ADMIN_TOKENS:
        raise HTTPException(status_code=401, detail="Unauthorized: Admin access credentials required.")
    return True

# Admin Auth Endpoint
@app.post("/api/admin/login")
def admin_login(payload: AdminLoginPayload):
    if payload.pin.strip() == ADMIN_PIN:
        token = "cold_dossier_master_key_8888"
        return {"success": True, "token": token, "message": "Access Granted"}
    raise HTTPException(status_code=401, detail="Invalid Admin Passcode")

# Public Endpoint: Submit a Case Tip / Cold Case Suggestion
@app.post("/api/tips")
def submit_case_tip(payload: CaseTipPayload):
    conn = get_db()
    cur = conn.cursor()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cur.execute("""
    INSERT INTO case_tips (case_title, location_year, details, links, submitter, email, status, created_at)
    VALUES (?, ?, ?, ?, ?, ?, 'PENDING', ?)
    """, (
        payload.case_title.strip(),
        payload.location_year.strip(),
        payload.details.strip(),
        payload.links.strip(),
        payload.submitter.strip() or "Anonymous Sleuth",
        payload.email.strip(),
        now_str
    ))
    tip_id = cur.lastrowid
    conn.commit()
    conn.close()
    return {"success": True, "id": tip_id, "message": "Tip received. Our cold case team will review your lead."}

# Protected: Admin View Pending Tips
@app.get("/api/admin/tips")
def list_tips(x_admin_token: Optional[str] = Header(None)):
    verify_admin(x_admin_token)
    conn = get_db()
    cur = conn.cursor()
    rows = cur.execute("SELECT * FROM case_tips ORDER BY id DESC").fetchall()
    result = [dict(r) for r in rows]
    conn.close()
    return result

# Protected: Admin Delete / Dismiss Tip
@app.delete("/api/admin/tips/{tip_id}")
def delete_tip(tip_id: int, x_admin_token: Optional[str] = Header(None)):
    verify_admin(x_admin_token)
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM case_tips WHERE id = ?", (tip_id,))
    conn.commit()
    conn.close()
    return {"success": True}

# Public: Cases List
@app.get("/api/cases")
def list_cases(
    category: Optional[str] = Query(None),
    q: Optional[str] = Query(None),
    sort: Optional[str] = Query("newest")
):
    conn = get_db()
    cur = conn.cursor()
    query = "SELECT id, case_code, title, excerpt, category, intensity_level, read_time, author, banner_url, views, likes, created_at FROM cases WHERE 1=1"
    params = []

    if category and category not in ("All Cases",):
        query += " AND category = ?"
        params.append(category)

    if q:
        query += " AND (title LIKE ? OR excerpt LIKE ? OR content LIKE ?)"
        wildcard = f"%{q}%"
        params.extend([wildcard, wildcard, wildcard])

    if sort == "popular":
        query += " ORDER BY views DESC"
    elif sort == "intensity":
        query += " ORDER BY intensity_level DESC, views DESC"
    else:
        query += " ORDER BY id DESC"

    rows = cur.execute(query, params).fetchall()
    result = [dict(r) for r in rows]
    conn.close()
    return result

@app.get("/api/cases/{case_id}")
def get_case(case_id: int):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE cases SET views = views + 1 WHERE id = ?", (case_id,))
    conn.commit()

    row = cur.execute("SELECT * FROM cases WHERE id = ?", (case_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Case file not found")

    case_data = dict(row)
    case_data["timeline"] = json.loads(case_data.get("timeline_json") or "[]")
    case_data["evidence"] = json.loads(case_data.get("evidence_json") or "[]")
    case_data["poll_options"] = json.loads(case_data.get("poll_options_json") or "[]")

    comments = cur.execute(
        "SELECT * FROM comments WHERE case_id = ? ORDER BY id DESC", (case_id,)
    ).fetchall()
    case_data["comments"] = [dict(c) for c in comments]

    conn.close()
    return case_data

# Protected: Only Admin can create cases
@app.post("/api/cases")
def create_case(payload: NewCasePayload, x_admin_token: Optional[str] = Header(None)):
    verify_admin(x_admin_token)

    conn = get_db()
    cur = conn.cursor()

    code = payload.case_code.strip() if payload.case_code else None
    if not code:
        code = f"CASE-US-{datetime.now().strftime('%Y%m%d%H%M%S')[-6:]}"

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    banner = payload.banner_url.strip() if payload.banner_url else ""
    if not banner:
        banner = "https://images.unsplash.com/photo-1509198397868-475647b2a1e5?auto=format&fit=crop&w=1200&q=80"

    try:
        cur.execute("""
        INSERT INTO cases (
            case_code, title, excerpt, content, category, intensity_level,
            read_time, author, banner_url, timeline_json, evidence_json,
            poll_question, poll_options_json, created_at, views, likes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 0)
        """, (
            code, payload.title.strip(), payload.excerpt.strip(), payload.content.strip(),
            payload.category, payload.intensity_level, payload.read_time,
            payload.author.strip() or "Senior Profiler", banner,
            json.dumps(payload.timeline or [], ensure_ascii=False),
            json.dumps(payload.evidence or [], ensure_ascii=False),
            payload.poll_question,
            json.dumps(payload.poll_options or [], ensure_ascii=False),
            now_str
        ))
        new_id = cur.lastrowid
        conn.commit()
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=f"Cannot publish case: {str(e)}")

    conn.close()
    return {"success": True, "id": new_id, "case_code": code}

# Protected: Only Admin can delete cases
@app.delete("/api/cases/{case_id}")
def delete_case(case_id: int, x_admin_token: Optional[str] = Header(None)):
    verify_admin(x_admin_token)

    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM comments WHERE case_id = ?", (case_id,))
    cur.execute("DELETE FROM cases WHERE id = ?", (case_id,))
    conn.commit()
    conn.close()
    return {"success": True}

# Protected: Only Admin can update existing cases
@app.put("/api/cases/{case_id}")
def update_case(case_id: int, payload: NewCasePayload, x_admin_token: Optional[str] = Header(None)):
    verify_admin(x_admin_token)

    conn = get_db()
    cur = conn.cursor()

    banner = payload.banner_url.strip() if payload.banner_url else ""
    if not banner:
        banner = "https://images.unsplash.com/photo-1509198397868-475647b2a1e5?auto=format&fit=crop&w=1200&q=80"

    try:
        cur.execute("""
        UPDATE cases SET
            title = ?,
            excerpt = ?,
            content = ?,
            category = ?,
            intensity_level = ?,
            read_time = ?,
            author = ?,
            banner_url = ?
        WHERE id = ?
        """, (
            payload.title.strip(),
            payload.excerpt.strip(),
            payload.content.strip(),
            payload.category,
            payload.intensity_level,
            payload.read_time,
            payload.author.strip() or "Senior Profiler",
            banner,
            case_id
        ))
        conn.commit()
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=f"Cannot update case: {str(e)}")

    conn.close()
    return {"success": True, "id": case_id}

@app.post("/api/cases/{case_id}/like")
def toggle_like(case_id: int):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE cases SET likes = likes + 1 WHERE id = ?", (case_id,))
    conn.commit()
    row = cur.execute("SELECT likes FROM cases WHERE id = ?", (case_id,)).fetchone()
    conn.close()
    return {"likes": row["likes"] if row else 0}

@app.post("/api/cases/{case_id}/vote")
def vote_poll(case_id: int, request_data: Dict[str, Any]):
    option_idx = request_data.get("option_index")
    conn = get_db()
    cur = conn.cursor()
    row = cur.execute("SELECT poll_options_json FROM cases WHERE id = ?", (case_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Case not found")

    options = json.loads(row["poll_options_json"] or "[]")
    if 0 <= option_idx < len(options):
        options[option_idx]["votes"] = options[option_idx].get("votes", 0) + 1
        cur.execute("UPDATE cases SET poll_options_json = ? WHERE id = ?", (json.dumps(options, ensure_ascii=False), case_id))
        conn.commit()

    conn.close()
    return {"options": options}

@app.post("/api/cases/{case_id}/comments")
def add_comment(case_id: int, payload: CommentPayload):
    conn = get_db()
    cur = conn.cursor()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute("""
    INSERT INTO comments (case_id, author, comment, theory_vote, created_at)
    VALUES (?, ?, ?, ?, ?)
    """, (case_id, payload.author.strip() or "Anonymous Sleuth", payload.comment.strip(), payload.theory_vote, now_str))
    conn.commit()
    conn.close()
    return {"success": True}

@app.get("/api/categories")
def get_categories():
    return [
        {"name": "All Cases", "icon": "fa-layer-group", "desc": "All active dossiers"},
        {"name": "Latest News", "icon": "fa-bolt-lightning", "desc": "Daily crime wire, breaking cases & courtroom news"},
        {"name": "Classic Cases", "icon": "fa-clock-rotate-left", "desc": "Legendary historical investigations"},
        {"name": "Most Notorious", "icon": "fa-skull-crossbones", "desc": "Infamous killers & masterminds"}
    ]

# Serve Favicon and OG Banner directly from root
@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    ico_path = os.path.join(STATIC_DIR, "favicon.ico")
    if os.path.exists(ico_path):
        return FileResponse(ico_path, media_type="image/x-icon")
    raise HTTPException(status_code=404)

@app.get("/og-banner.jpg", include_in_schema=False)
def og_banner():
    banner_path = os.path.join(STATIC_DIR, "og-banner.jpg")
    if os.path.exists(banner_path):
        return FileResponse(banner_path, media_type="image/jpeg")
    raise HTTPException(status_code=404)

# Serve Frontend Pages with Dynamic Open Graph Social Previews (Zalo, Facebook, Telegram, Messenger)
@app.get("/", response_class=HTMLResponse)
@app.get("/case/{case_id}", response_class=HTMLResponse)
@app.get("/dossier/{case_id}", response_class=HTMLResponse)
def index_page(request: Request, case_id: Optional[int] = None, case: Optional[int] = None, id: Optional[int] = None):
    index_file = os.path.join(STATIC_DIR, "index.html")
    if not os.path.exists(index_file):
        return HTMLResponse("<h1>Initializing The Cold Dossier...</h1>")

    with open(index_file, "r", encoding="utf-8") as f:
        content = f.read()

    # Determine if requesting a specific case dossier
    target_id = case_id or case or id
    if not target_id:
        # Check query string params
        q_case = request.query_params.get("case") or request.query_params.get("id")
        if q_case and q_case.isdigit():
            target_id = int(q_case)

    if target_id:
        try:
            conn = get_db()
            row = conn.execute("SELECT * FROM cases WHERE id = ?", (target_id,)).fetchone()
            conn.close()
            if row:
                base_url = "https://fman.site"
                title = f"{row['title']} — The Cold Dossier"
                excerpt = (row['excerpt'] or "Declassified case files, forensic timelines, and unsolved mysteries.").strip().replace('"', '&quot;')
                banner = row['banner_url'] or f"{base_url}/og-banner.jpg"
                if banner.startswith("/"):
                    banner = f"{base_url}{banner}"
                permalink = f"{base_url}/?case={target_id}"

                # Replace Title & Description in HTML & Meta tags
                content = content.replace("The Cold Dossier — Classified True Crime Archives", title)
                content = content.replace(
                    "Declassified case files, forensic timelines, and unsolved mysteries. Read the full investigation dossiers.",
                    excerpt
                )
                content = content.replace(
                    "Explore declassified case files, forensic timelines, and unsolved mysteries. Dive into the evidence behind history’s most chilling true crime archives.",
                    excerpt
                )
                content = content.replace("https://fman.site/og-banner.jpg", banner)
                content = content.replace('content="https://fman.site/"', f'content="{permalink}"')
        except Exception as e:
            pass

    return HTMLResponse(
        content=content,
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate, max-age=0",
            "Pragma": "no-cache",
            "Expires": "0"
        }
    )

@app.get("/admin", response_class=HTMLResponse)
def admin_page():
    admin_file = os.path.join(STATIC_DIR, "admin.html")
    if os.path.exists(admin_file):
        with open(admin_file, "r", encoding="utf-8") as f:
            return f.read()
    return "<h1>Admin Console Not Found</h1>"

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8888))
    print(f"Launching The Cold Dossier at http://localhost:{port}")
    uvicorn.run("app:app", host="0.0.0.0", port=port, reload=False)

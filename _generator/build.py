#!/usr/bin/env python3
"""Static site generator for go2padel.co.uk.

Usage:  python3 build.py ../site
Edit TOWNS / GUIDES below (or append to them), re-run, upload the site folder.
"""
import html
import json
import re
import sys
from pathlib import Path

DOMAIN = "https://go2padel.co.uk"
SITE = "go2padel.co.uk"
TAGLINE = "The independent padel court finder"
CHECKED = "December 2026"
CHECKED_ISO = "2026-12-31"
CONTACT = "hello@go2padel.co.uk"
# Paste your Formspree form ID here (the part after formspree.io/f/). The enquiry form will not send until you do.
FORMSPREE_ID = "xkgzkneg"

# ---------------------------------------------------------------- data
# venue: name, where, courts, access, url, link (label for the url), note (optional)
TOWNS = [
    {
        "slug": "sheffield", "name": "Sheffield", "region": "South Yorkshire",
        "intro": "Sheffield went from no padel courts to a full local scene in about two years. "
                 "The city's first court opened in April 2024, and there is now a mix of large indoor "
                 "clubs, covered park courts and tennis clubs with a padel court, plus a volunteer-run "
                 "Sheffield & District Padel League.",
        "near": ["rotherham", "dronfield", "chesterfield", "barnsley"],
        "venues": [
            {"name": "Play Padel Sheffield", "where": "Abbeydale Road South, S17 3LJ",
             "courts": "3 doubles courts and 1 singles court, under cover", "access": "Pay and play, memberships available",
             "url": "https://playtomic.com/play-padel-sheffield/9e22e957-fffb-4509-a3cd-8ada63d8a10d", "link": "Book on Playtomic"},
            {"name": "Play Padel Meadowhall", "where": "Vulcan Road, Meadowhall (opposite AirHop)",
             "courts": "8 indoor courts, with a cafe, bar and warm-up gym", "access": "Pay and play",
             "url": "https://www.thestar.co.uk/business/padel-venue-to-open-at-meadowhall-in-sheffield-as-craze-continues-to-grow-9140932", "link": "Read about the venue",
             "note": "Opened in autumn 2026."},
            {"name": "Club de Padel Sheffield", "where": "Boyland Street, Neepsend, S3 8AS",
             "courts": "5 indoor courts in a converted warehouse", "access": "Pay and play, booked through Playtomic",
             "url": "https://www.capitalandcentric.com/journal/club-de-padel-sheffield", "link": "Venue details"},
            {"name": "UNO Padel Club Sheffield", "where": "324 Coleford Road, S9 5NF",
             "courts": "3 courts", "access": "Pay and play, memberships available",
             "url": "https://playtomic.com/tenant/469310a3-7532-42d8-adf7-05074986ba4c", "link": "Book on Playtomic"},
            {"name": "Courtside Hillsborough Park", "where": "Hillsborough Park, S6 2AA",
             "courts": "2 covered, floodlit courts", "access": "Pay and play",
             "url": "https://courtside.uk/about/build/projects/hillsborough", "link": "Venue details"},
            {"name": "Ecclesall Lawn Tennis and Padel Club", "where": "Ecclesall, Sheffield",
             "courts": "Home of the first padel court in Sheffield (April 2024)", "access": "Check with the club",
             "url": "https://welcometosheffield.co.uk/content/articles/padel-and-pickleball-places-in-sheffield/", "link": "Welcome to Sheffield listing"},
        ],
    },
    {
        "slug": "rotherham", "name": "Rotherham", "region": "South Yorkshire",
        "intro": "This page covers courts proposed at Rotherham sports clubs and the nearest venues we list. "
                 "Players in the west of the borough are a short drive from the Sheffield venues at "
                 "Meadowhall and Coleford Road, which are listed on our Sheffield page.",
        "h1": "Padel courts near Rotherham",
        "title": "Padel Courts Near Rotherham: Where to Play",
        "desc": "Where to play padel in and around Rotherham, South Yorkshire: planned courts and the nearest venues, with links.",
        "near": ["sheffield", "doncaster", "barnsley"],
        "venues": [
            {"name": "Upper Haugh Cricket Club (planned)", "open": False, "where": "Wentworth Road, S62 7SL",
             "courts": "3 courts proposed in a 2026 planning application", "access": "Planned to be open to non-members",
             "url": "https://moderngov.rotherham.gov.uk/documents/s158940/COMREP250626.pdf", "link": "Planning report",
             "note": "Not confirmed as open. Check before travelling."},
        ],
    },
    {
        "slug": "doncaster", "name": "Doncaster", "region": "South Yorkshire",
        "intro": "Doncaster has a large indoor pay-and-play club on York Road and two roofed courts at a "
                 "lakeside resort near Auckley. The council itself runs no padel courts, so everything here is "
                 "privately operated.",
        "near": ["rotherham", "barnsley", "wakefield"],
        "venues": [
            {"name": "Padel Master Doncaster", "where": "York Road, DN5 9TP",
             "courts": "8 indoor courts: 6 doubles and 2 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/en/clubs/padel-master-doncaster", "link": "Book on Playtomic"},
            {"name": "Lake Y", "where": "Hayfield Lane, Auckley, DN9 3NP",
             "courts": "2 roofed outdoor doubles courts at a health and lifestyle resort", "access": "Booked through Playtomic. Check guest options with the resort",
             "url": "https://playtomic.com/en/clubs/lake-y", "link": "Playtomic listing"},
        ],
    },
    {
        "slug": "barnsley", "name": "Barnsley", "region": "South Yorkshire",
        "intro": "Barnsley's padel is centred on Shaw Lane Sports Club, where outdoor floodlit courts opened in 2024 "
                 "and have since been expanded.",
        "near": ["sheffield", "wakefield", "huddersfield", "rotherham"],
        "venues": [
            {"name": "Barnsley Padel Club", "where": "Shaw Lane Sports Club, Shaw Lane, S70 6HZ",
             "courts": "4 floodlit outdoor courts", "access": "Open to members and non-members",
             "url": "https://playtomic.com/clubs/barnsley-padel-club", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "dronfield", "name": "Dronfield", "region": "Derbyshire",
        "intro": "Dronfield sits between Sheffield and Chesterfield and has two venues on Callywhite Lane: an "
                 "indoor club and outdoor courts at a football centre. It is a handy option for players in south "
                 "Sheffield and north Derbyshire.",
        "near": ["sheffield", "chesterfield"],
        "venues": [
            {"name": "Padel 18", "where": "Units 5C and 5D, Callywhite Lane, S18 2NS",
             "courts": "4 indoor doubles courts and 1 indoor singles court", "access": "Pay and play, booked through Playtomic",
             "url": "https://www.whitehouse-clinic.co.uk/articles-and-advice/where-to-play-padel-in-sheffield-derbyshire-and-nottinghamshire", "link": "Venue write-up",
             "note": "Listed as open 06:00 to 23:00 daily."},
            {"name": "This is Padel Dronfield", "where": "The Akademy Football Centre, Callywhite Lane, S18 2XR",
             "courts": "3 outdoor doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/this-is-padel-dronfield", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "chesterfield", "name": "Chesterfield", "region": "Derbyshire",
        "intro": "Chesterfield was one of the largest UK towns without a padel club until 2026. It now has outdoor "
                 "courts in Queen's Park and an indoor club a few miles south at Clay Cross.",
        "near": ["dronfield", "sheffield", "mansfield", "derby"],
        "venues": [
            {"name": "Atmos Padel Chesterfield", "where": "Queen's Park, Park Road / Boythorpe Avenue, S40 2LE",
             "courts": "4 outdoor panoramic doubles courts", "access": "Pay and play",
             "url": "https://playtomic.com/clubs/atmos-padel-chesterfield", "link": "Book on Playtomic",
             "note": "Opened in August 2026."},
            {"name": "Cross Padel", "where": "Unit 1, Oak Leaf Close, Clay Cross, S45 9UZ",
             "courts": "5 indoor panoramic doubles courts", "access": "Pay and play",
             "url": "https://playtomic.com/clubs/cross-padel", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "leeds", "name": "Leeds", "region": "West Yorkshire",
        "intro": "Leeds has the biggest choice of padel in Yorkshire, including one of the largest clubs in the "
                 "country. Venues are split between large indoor centres, smaller indoor clubs and outdoor courts at "
                 "sports clubs.",
        "near": ["bradford", "wakefield", "harrogate", "york"],
        "venues": [
            {"name": "Slazenger Padel Club Leeds North", "where": "Plateworks, Coal Road, LS14",
             "courts": "12 indoor courts", "access": "Pay and play, memberships available",
             "url": "https://playtomic.com/clubs/slazenger-padel-clubs-leeds", "link": "Book on Playtomic"},
            {"name": "Optimum Padel", "where": "Unit 4, Cross Green Vale, LS9 0SJ",
             "courts": "8 indoor courts", "access": "Pay and play",
             "url": "https://playtomic.com/clubs/optimum-padel", "link": "Book on Playtomic"},
            {"name": "Pukka Padel Leeds", "where": "Pontefract Lane, LS9 0RA",
             "courts": "4 outdoor doubles courts", "access": "Pay and play",
             "url": "https://playtomic.com/clubs/pukka-padel-leeds", "link": "Book on Playtomic"},
            {"name": "Pure Padel North Leeds", "where": "Moor Allerton Golf Club, Coal Road, LS17 9NH",
             "courts": "4 outdoor doubles courts with a clubhouse", "access": "Pay and play",
             "url": "https://playtomic.com/clubs/pure-padel-north-leeds", "link": "Book on Playtomic"},
            {"name": "Rawdon Golf, Lawn Tennis and Padel Club", "where": "Buckstone Drive, Rawdon, LS19 6BB",
             "courts": "2 outdoor courts", "access": "Check with the club",
             "url": "https://lta.org.uk/play/book-a-tennis-court/courts/rawdon-golflawn-tennis--padel-club_bb8257cb-76e7-403b-bdd3-aa3fd2721278", "link": "LTA listing"},
            {"name": "David Lloyd Leeds", "where": "Leeds",
             "courts": "3 outdoor courts", "access": "David Lloyd members, booked in the club app",
             "url": "https://www.davidlloyd.co.uk/clubs/leeds/club-facilities/padel/", "link": "Club page"},
            {"name": "Midfield Padel and Wellness Centre", "where": "Common Lane, East Ardsley, WF3 2EF",
             "courts": "3 indoor doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/midfield-padel-wellness-centre", "link": "Book on Playtomic"},
            {"name": "Chapel Allerton Lawn Tennis and Squash Club", "where": "Wensley Avenue, LS7 3QX",
             "courts": "2 outdoor courts", "access": "Check with the club",
             "url": "https://ltapadel.org.uk/play/padel-in-your-area/padel-in-leeds/", "link": "LTA Padel listing"},
            {"name": "Last Sun Dance Padel Club", "where": "22 Felnex Close, LS9 0TN",
             "courts": "1 indoor court", "access": "Check with the club",
             "url": "https://ltapadel.org.uk/play/padel-in-your-area/padel-in-leeds/", "link": "LTA Padel listing"},
        ],
    },
    {
        "slug": "wakefield", "name": "Wakefield", "region": "West Yorkshire",
        "intro": "Wakefield has two outdoor clubs attached to existing sports grounds, and an indoor venue from a "
                 "national operator was announced for late 2026.",
        "near": ["leeds", "barnsley", "huddersfield", "doncaster"],
        "venues": [
            {"name": "Wakefield Sports and Padel Club", "where": "Eastmoor Road, WF1 3RR",
             "courts": "4 outdoor courts", "access": "Pay and play, memberships available",
             "url": "https://playtomic.com/clubs/wakefield-sports-padel-club", "link": "Book on Playtomic"},
            {"name": "Castle Padel Club", "where": "Sandal Rugby Club, Standbridge Lane, WF2 7DY",
             "courts": "4 outdoor panoramic courts", "access": "Pay and play, memberships available",
             "url": "https://playtomic.com/clubs/castle-padel-club", "link": "Book on Playtomic"},
            {"name": "Vida Del Padel Wakefield", "open": False, "where": "Unit 1, Navigation Yard, WF1 5PQ",
             "courts": "5 courts planned: 4 doubles and 1 singles", "access": "Pay and play",
             "url": "https://www.wakefieldfirst.com/news/new-padel-and-reformer-pilates-club-coming-to-wakefield-this-november/", "link": "Opening announcement",
             "note": "Announced for November 2026. The club's own page still said opening soon in early December 2026, so check before travelling."},
        ],
    },
    {
        "slug": "huddersfield", "name": "Huddersfield", "region": "West Yorkshire",
        "intro": "Huddersfield has two covered courts at the town's lawn tennis and squash club, open to "
                 "non-members all year, and a nine-court club in a former indoor football centre at Waterloo, "
                 "east of the town centre.",
        "near": ["bradford", "wakefield", "leeds", "manchester"],
        "venues": [
            {"name": "Game4Padel at Huddersfield LTSC", "where": "Cemetery Road, HD1 5NF",
             "courts": "2 covered, floodlit courts", "access": "Open to all, with member discounts",
             "url": "https://www.game4padel.com/england-venues/huddersfield-ltsc", "link": "Venue page"},
            {"name": "Padel Shed Huddersfield", "where": "Tandem Industrial Estate, Waterloo, Huddersfield",
             "courts": "9 courts", "access": "Memberships and pay and play, booked in the club's own app",
             "url": "https://thepadelpaper.com/padel-shed-huddersfield-data-on-the-court/", "link": "Read about the venue",
             "note": "Opened in October 2025, according to The Padel Paper. We could not open the club's own site when we checked in December 2026, so confirm times with the club."},
        ],
    },
    {
        "slug": "nottingham", "name": "Nottingham", "region": "Nottinghamshire",
        "intro": "Nottingham has a large indoor club near the city centre, outdoor pay-and-play courts and covered "
                 "courts at the city's tennis centre, with a further indoor venue listed as opening.",
        "near": ["derby", "mansfield", "leicester", "lincoln"],
        "venues": [
            {"name": "Pure Padel Nottingham", "where": "1 Iremonger Road, NG2",
             "courts": "7 indoor courts", "access": "Pay and play",
             "url": "https://playtomic.com/clubs/pure-padel-nottingham", "link": "Book on Playtomic"},
            {"name": "Nottingham Padel Centre", "where": "Nottingham, NG2 3HJ",
             "courts": "4 outdoor courts", "access": "Pay and play, no membership needed",
             "url": "https://nottinghampadelcentre.com/en", "link": "Venue website"},
            {"name": "Lexus Nottingham Tennis Centre", "where": "University Boulevard, NG7 2QH",
             "courts": "3 covered outdoor courts", "access": "Pay and play",
             "url": "https://www.nottinghamtenniscentre.co.uk/padel/", "link": "Venue website"},
            {"name": "David Lloyd Nottingham West Bridgford", "where": "West Bridgford, NG2 7HX",
             "courts": "Outdoor courts", "access": "David Lloyd members, booked in the club app",
             "url": "https://www.davidlloyd.co.uk/clubs/nottingham-west-bridgford/padel/", "link": "Club page"},
            {"name": "PadelPlex Nottingham", "open": False, "where": "Redfield Way, NG7 2UW",
             "courts": "Indoor venue with a show court", "access": "Pay and play",
             "url": "https://playtomic.com/clubs/padelplex-nottingham", "link": "Playtomic listing",
             "note": "Listed as opening soon when we checked. Confirm before travelling."},
        ],
    },
    {
        "slug": "derby", "name": "Derby", "region": "Derbyshire",
        "intro": "Derby was an early adopter, with a large indoor centre on Pride Park since 2022, and now has a "
                 "second big indoor venue in the city centre.",
        "near": ["nottingham", "burton-upon-trent", "chesterfield", "mansfield"],
        "venues": [
            {"name": "Just Padel Derby", "where": "Derwent Parade, Pride Park, DE24 8BW",
             "courts": "11 indoor courts", "access": "Pay and play",
             "url": "https://playtomic.com/clubs/we-are-padel-derby", "link": "Book on Playtomic",
             "note": "Previously listed as We Are Padel Derby. Playtomic now shows the club as Just Padel."},
            {"name": "S3 Padel Derby", "where": "London Road, next to Derbion, DE1 2PL",
             "courts": "10 indoor panoramic doubles courts", "access": "Pay and play",
             "url": "https://playtomic.com/clubs/s3-padel-derby", "link": "Book on Playtomic"},
            {"name": "Derbyshire Tennis Centre", "where": "Ashe Place, DE23 8BF",
             "courts": "1 outdoor court", "access": "Open to members and non-members",
             "url": "https://playtomic.com/clubs/derbyshire-tennis-centre", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "mansfield", "name": "Mansfield", "region": "Nottinghamshire",
        "intro": "Mansfield has two places to play: covered courts next to the football ground on Quarry Lane, "
                 "and a large indoor club on the Crown Farm Industrial Estate at Forest Town. Both also serve "
                 "players from north Nottinghamshire and the Derbyshire border.",
        "near": ["chesterfield", "nottingham", "derby"],
        "venues": [
            {"name": "World Padel Academy Mansfield", "where": "Mansfield Town FC, Quarry Lane, NG18 5DA",
             "courts": "4 covered courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/wpa-mansfield", "link": "Book on Playtomic"},
            {"name": "Padel Up Mansfield", "where": "Windsor Court, Crown Farm Industrial Estate, NG19 0FN",
             "courts": "9 indoor courts listed: 7 doubles and 2 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/padel-up-mansfield", "link": "Book on Playtomic",
             "note": "A news report on 21 December 2026 said five courts were in use while the rest were being fitted out. Check the booking page for which courts are available."},
        ],
    },
    {
        "slug": "lincoln", "name": "Lincoln", "region": "Lincolnshire",
        "intro": "Lincoln has three small indoor clubs: one on Bishops Trade Park north-east of the city "
                 "centre, one on Great Northern Terrace just south of it, and a single-court venue at "
                 "North Hykeham. All three take bookings through Playtomic.",
        "near": ["nottingham", "hull", "doncaster", "mansfield"],
        "venues": [
            {"name": "Vida Del Padel Lincoln", "where": "Unit C4, Bishops Trade Park, LN2 4ZS",
             "courts": "3 indoor courts: 2 doubles and 1 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://vidadelpadel.com/pages/lincoln", "link": "Club page"},
            {"name": "Got Padel Club", "where": "14-18 Venture Park, Great Northern Terrace, LN5 8FE",
             "courts": "2 indoor doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/gotpadelclub", "link": "Book on Playtomic"},
            {"name": "Eat Sleep Padel", "where": "Unit 2, Discovery Park, Whisby Road, North Hykeham, LN6 3AN",
             "courts": "1 indoor doubles court", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/eat-sleep-padel-lincoln", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "york", "name": "York", "region": "North Yorkshire",
        "intro": "York has a mostly covered club at Clifton Moor, university courts open to the public, and "
                 "courts for members at David Lloyd.",
        "near": ["harrogate", "leeds", "hull"],
        "venues": [
            {"name": "Pure Padel York", "where": "Clifton Moor Retail Park, Stirling Road, YO30 4XY",
             "courts": "4 covered courts and 1 outdoor court", "access": "Pay and play",
             "url": "https://playtomic.com/clubs/pure-padel-york", "link": "Book on Playtomic"},
            {"name": "York St John University Sports Park", "where": "York St John University Sports Park",
             "courts": "3 courts, with racket hire", "access": "Open to the public, booked through Playtomic",
             "url": "https://www.yorksj.ac.uk/news/2025/padel-sports-park/", "link": "University announcement"},
            {"name": "David Lloyd York", "where": "York, YO10 3LG",
             "courts": "2 outdoor courts", "access": "David Lloyd members, booked in the club app",
             "url": "https://www.davidlloyd.co.uk/clubs/york/padel/", "link": "Club page"},
        ],
    },
    {
        "slug": "hull", "name": "Hull", "region": "East Yorkshire",
        "intro": "Hull's two main clubs are both off National Avenue, and there are several smaller venues across "
                 "East Yorkshire within a short drive. The University of Hull has also said it is exploring "
                 "plans for padel courts.",
        "near": ["york", "lincoln", "doncaster"],
        "venues": [
            {"name": "Court De Padel Hull", "where": "Unit 3, National Avenue, HU5 4HF",
             "courts": "6 doubles courts and 2 singles courts, plus 2 pickleball courts", "access": "Pay and play",
             "url": "https://playtomic.com/clubs/court-de-padel-hull", "link": "Book on Playtomic"},
            {"name": "East Coast Padel Hull", "where": "Active+, Harpings Road, National Avenue, HU5 4JF",
             "courts": "3 courts: 2 roofed doubles courts and 1 outdoor singles court", "access": "Pay and play, memberships available",
             "url": "https://playtomic.com/clubs/east-coast-padel", "link": "Book on Playtomic",
             "note": "Listed as open 06:00 to 23:00."},
            {"name": "University of Hull (planned)", "open": False, "where": "University of Hull campus",
             "courts": "Number of courts not announced", "access": "Not announced",
             "url": "https://sport.hull.ac.uk/facilities/padel/", "link": "University page",
             "note": "The university said it was exploring plans for padel courts when we checked in December 2026. Nothing is open yet."},
        ],
    },
    {
        "slug": "manchester", "name": "Manchester", "region": "Greater Manchester",
        "intro": "Greater Manchester has one of the biggest padel scenes outside London, from a 17-court indoor "
                 "club in Ardwick and an 11-court centre at Trafford to city-centre outdoor courts. It was also "
                 "the first UK city to agree a local padel plan with the LTA.",
        "near": ["bolton", "bury", "rochdale", "oldham", "warrington", "liverpool", "huddersfield", "leeds"],
        "venues": [
            {"name": "Trafford City Padel", "where": "15 Trafford Way, M41 7JA",
             "courts": "11 indoor courts", "access": "Pay and play",
             "url": "https://www.ltapadel.org.uk/play/padel-in-your-area/padel-in-manchester", "link": "LTA Padel listing"},
            {"name": "Carbon Padel Club Manchester", "where": "Unit 9, Vaughan Street Industrial Estate, Ardwick, M12 5BT",
             "courts": "17 indoor courts: 12 doubles and 5 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/carbon-padel-club", "link": "Book on Playtomic"},
            {"name": "Pure Padel Manchester", "where": "24 Dutton Street, Cheetham Hill, M3 1LE",
             "courts": "6 indoor courts", "access": "Pay and play",
             "url": "https://www.ltapadel.org.uk/play/padel-in-your-area/padel-in-manchester", "link": "LTA Padel listing"},
            {"name": "Powerleague Manchester Nicholls", "where": "Nicholls Community Football Centre, Dalberg Street, M12 6BN",
             "courts": "6 covered courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://www.powerleague.com/padel/north-west", "link": "Venue page"},
            {"name": "Manchester Padel Club", "where": "South Manchester Sports Club, St Ann's Road North, Heald Green, SK8",
             "courts": "4 covered courts and 3 outdoor courts", "access": "Pay and play",
             "url": "https://playtomic.com/clubs/811ddf98-330d-4902-939d-b5a6f2e8ff38", "link": "Book on Playtomic"},
            {"name": "Soul Padel Stockport", "where": "George's Road, Stockport, SK4",
             "courts": "6 covered outdoor courts", "access": "Pay and play",
             "url": "https://www.ltapadel.org.uk/play/padel-in-your-area/padel-in-manchester", "link": "LTA Padel listing"},
            {"name": "Club de Padel Manchester", "where": "Owen Street, M15 4TQ",
             "courts": "4 outdoor courts", "access": "Pay and play",
             "url": "https://www.ltapadel.org.uk/play/padel-in-your-area/padel-in-manchester", "link": "LTA Padel listing"},
            {"name": "The Northern", "where": "Palatine Road, West Didsbury, M20 3YA",
             "courts": "2 outdoor courts", "access": "Check with the club",
             "url": "https://thenorthern.co.uk/padel/", "link": "Club page"},
            {"name": "David Lloyd Manchester Trafford City", "where": "Trafford City, Manchester",
             "courts": "3 outdoor courts", "access": "David Lloyd members, booked in the club app",
             "url": "https://www.davidlloyd.co.uk/clubs/manchester-trafford-city/padel", "link": "Club page"},
        ],
    },
    {
        "slug": "liverpool", "name": "Liverpool", "region": "Merseyside",
        "intro": "Liverpool has grown quickly from a single set of courts at the cricket club to indoor, covered "
                 "and outdoor clubs across the city, including courts floating on Princes Dock. A 13-court "
                 "club at Speke is listed as coming soon.",
        "near": ["wirral", "st-helens", "warrington", "chester", "manchester", "preston"],
        "venues": [
            {"name": "Ignite Padel Speke", "where": "14 Stirling Road, Speke, L24 1AG",
             "courts": "10 indoor courts", "access": "Pay and play",
             "url": "https://ltapadel.org.uk/play/padel-in-your-area/padel-in-liverpool/", "link": "LTA Padel listing",
             "note": "Opened as the city's first indoor padel centre."},
            {"name": "Ignite Padel Queens Drive", "where": "433 Queens Drive (Vagabonds Lawn Tennis), L13 0AG",
             "courts": "6 floodlit outdoor courts", "access": "Pay and play",
             "url": "https://ltapadel.org.uk/play/padel-in-your-area/padel-in-liverpool/", "link": "LTA Padel listing"},
            {"name": "Game4Padel at Liverpool Cricket Club", "where": "Aigburth Road, Aigburth",
             "courts": "3 outdoor courts", "access": "Open to all, with member benefits",
             "url": "https://www.liverpoolcricketclub.co.uk/sports/padel/", "link": "Club page"},
            {"name": "Powerleague Liverpool", "where": "2 Whittle Street, L5 2SQ",
             "courts": "4 covered doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/powerleague-liverpool", "link": "Book on Playtomic"},
            {"name": "West Derby Padel", "where": "Yew Tree Lane, West Derby, L12 9HQ",
             "courts": "3 outdoor courts", "access": "Pay and play",
             "url": "https://ltapadel.org.uk/play/padel-in-your-area/padel-in-liverpool/", "link": "LTA Padel listing"},
            {"name": "Vibora Liverpool Waters", "where": "Princes Dock, Liverpool Waters, L3 1QW",
             "courts": "2 outdoor courts on a floating platform", "access": "Pay and play",
             "url": "https://ltapadel.org.uk/play/padel-in-your-area/padel-in-liverpool/", "link": "LTA Padel listing"},
            {"name": "Agri Padel", "where": "Lower Road, Halewood, L26 3UB",
             "courts": "2 indoor courts", "access": "Booked through Playtomic",
             "url": "https://ltapadel.org.uk/play/padel-in-your-area/padel-in-liverpool/", "link": "LTA Padel listing"},
            {"name": "Panoramic Padel", "open": False, "where": "South Parade, Speke, L24 8QR",
             "courts": "11 indoor courts and 2 covered outdoor courts", "access": "Booked through Playtomic",
             "url": "https://ltapadel.org.uk/play/padel-in-your-area/padel-in-liverpool/", "link": "LTA Padel listing",
             "note": "The LTA lists this club, but its Playtomic page was still marked as coming soon when we checked in December 2026. Confirm it is open before travelling."},
        ],
    },
    {
        "slug": "newcastle", "name": "Newcastle", "region": "Tyne and Wear",
        "intro": "Tyneside's padel started with an indoor club in Benton. There is now a second club nearby at "
                 "Quorum Business Park, with canopy-covered courts, plus covered courts and a small indoor club "
                 "across the river in Gateshead.",
        "near": ["durham", "hartlepool", "middlesbrough", "darlington"],
        "venues": [
            {"name": "Project Padel Newcastle", "where": "Unit 40, 33 Bellingham Drive, Benton, NE12 9SZ",
             "courts": "3 indoor courts, with a cafe and changing rooms", "access": "Pay and play",
             "url": "https://playtomic.com/clubs/project-padel-newcastle", "link": "Book on Playtomic"},
            {"name": "Powerleague Gateshead", "where": "Ropery Road, Gateshead, NE8 2HD",
             "courts": "5 covered courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/powerleague-gateshead", "link": "Book on Playtomic"},
            {"name": "Padel Court Club Newcastle", "where": "Quorum Business Park, Benton Lane, NE12 8BU",
             "courts": "5 courts: 4 under a canopy (2 doubles and 2 singles) and 1 open-air doubles",
             "access": "Booked through Playtomic",
             "url": "https://playtomic.com/clubs/padel-court-club-newcastle", "link": "Book on Playtomic"},
            {"name": "Padel Up Tyneside", "where": "Unit 1B, Metro Riverside Park, Gateshead, NE11 9DJ",
             "courts": "3 indoor courts, 1 of them a singles court", "access": "Booked through Playtomic",
             "url": "https://playtomic.com/clubs/padel-up-tyneside", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "birmingham", "name": "Birmingham", "region": "West Midlands",
        "intro": "Birmingham's padel is spread across the city: indoor courts in Tyseley, covered courts in Aston and "
                 "Moseley, a venue under the railway arches in Digbeth, outdoor courts in Kings Norton and courts at "
                 "long-established tennis clubs.",
        "near": ["solihull", "dudley", "wolverhampton", "lichfield", "coventry", "stoke-on-trent", "derby", "nottingham"],
        "venues": [
            {"name": "Core Padel", "where": "Hay Hall Business Park, Redfern Road, Tyseley, B11 2BE",
             "courts": "6 indoor courts: 5 doubles and 1 singles", "access": "Pay and play",
             "url": "https://playtomic.com/clubs/core-padel-tyseley", "link": "Book on Playtomic"},
            {"name": "Connect Padel Birmingham", "where": "Birmingham Moseley Rugby Club, Yardley Wood Road, B13 0HN",
             "courts": "4 covered outdoor courts", "access": "Pay and play",
             "url": "https://www.ltapadel.org.uk/play/padel-in-your-area/padel-in-birmingham", "link": "LTA Padel listing"},
            {"name": "Neighbourhood Padel", "where": "102 Floodgate Street, Digbeth, B5 5SR",
             "courts": "4 courts under the railway arches, with a cafe bar and racket hire", "access": "Pay and play",
             "url": "https://playtomic.com/en/clubs/neighbourhood-padel", "link": "Book on Playtomic"},
            {"name": "Powerleague Birmingham", "where": "Salford Stadium, Lichfield Road, Aston, B6 7TG",
             "courts": "3 covered courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://www.powerleague.com/padel-birmingham", "link": "Venue page"},
            {"name": "The Padel Loft Aston", "where": "Aston University campus, Aston Triangle",
             "courts": "City-centre venue, about 10 minutes' walk from New Street station", "access": "Pay and play, booked in the Nettla app",
             "url": "https://www.whatsonlive.co.uk/birmingham/news/the-padel-loft-opens-in-birmingham/65814", "link": "Read about the venue"},
            {"name": "CorteSport", "where": "The Hayes Playing Fields, 300 Redhill Road, Kings Norton, B38 9EL",
             "courts": "3 outdoor courts", "access": "Check with the venue",
             "url": "https://www.ltapadel.org.uk/play/padel-in-your-area/padel-in-birmingham", "link": "LTA Padel listing"},
            {"name": "Four Oaks Tennis Club", "where": "28 Hartopp Road, Four Oaks, Sutton Coldfield, B74 2QR",
             "courts": "2 outdoor courts", "access": "Check with the club",
             "url": "https://www.ltapadel.org.uk/play/padel-in-your-area/padel-in-birmingham", "link": "LTA Padel listing"},
            {"name": "Edgbaston Priory Club", "where": "Sir Harrys Road, Edgbaston, B15 2UZ",
             "courts": "3 outdoor courts", "access": "Members' club",
             "url": "https://edgbastonpriory.com/padel/", "link": "Club page"},
            {"name": "David Lloyd Birmingham", "where": "Birmingham",
             "courts": "2 indoor courts", "access": "David Lloyd members, booked in the club app",
             "url": "https://www.davidlloyd.co.uk/clubs/birmingham/padel/", "link": "Club page"},
        ],
    },
    {
        "slug": "bradford", "name": "Bradford", "region": "West Yorkshire",
        "intro": "Bradford has two indoor clubs: one on a business park to the west of the centre and one inside a "
                 "city-centre leisure complex.",
        "near": ["leeds", "huddersfield", "harrogate"],
        "venues": [
            {"name": "Strike Padel", "where": "Unit 9, Beckside Business Park, Beckside Road, BD7 2BR",
             "courts": "12 indoor courts: 10 doubles and 2 singles", "access": "Pay and play, memberships available",
             "url": "https://playtomic.com/clubs/strike-padel", "link": "Book on Playtomic"},
            {"name": "Salus Padel at Bene Bradford", "where": "Wardley House, BD5 0AG",
             "courts": "4 indoor courts", "access": "Pay and play, memberships available",
             "url": "https://playtomic.com/clubs/salus-padel", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "harrogate", "name": "Harrogate", "region": "North Yorkshire",
        "intro": "Harrogate took up padel early and has more courts than most towns its size, led by a six-court "
                 "indoor centre at Hornbeam Park.",
        "near": ["leeds", "york", "bradford"],
        "venues": [
            {"name": "Surge Padel Harrogate", "where": "Hornbeam Park, HG2 8QT",
             "courts": "6 indoor courts", "access": "Pay and play, memberships available",
             "url": "https://playtomic.com/clubs/surge-padel-harrogate", "link": "Book on Playtomic"},
            {"name": "Harrogate Spa Tennis Centre", "where": "Claro Road, HG1 4BB",
             "courts": "2 covered courts", "access": "Pay and play",
             "url": "https://playtomic.com/clubs/harrogate-spa-tennis-centre", "link": "Book on Playtomic"},
            {"name": "Harrogate Sports and Fitness Club", "where": "Hookstone Wood Road, Harrogate",
             "courts": "2 outdoor courts, with more planned", "access": "Check with the club",
             "url": "https://thestrayferret.co.uk/news/latest/harrogate-set-to-get-new-padel-courts", "link": "Read about the venue"},
            {"name": "David Lloyd Harrogate", "where": "Oakdale Place, Harrogate",
             "courts": "2 outdoor courts", "access": "David Lloyd members, booked in the club app",
             "url": "https://www.davidlloyd.co.uk/clubs/harrogate/", "link": "Club page"},
        ],
    },
    {
        "slug": "stoke-on-trent", "name": "Stoke-on-Trent", "region": "Staffordshire",
        "intro": "Stoke-on-Trent has built up a good spread of padel quickly: an indoor club in the north of the "
                 "city, roofed courts at Fenton Manor and Trentham Lakes, and outdoor courts at Milton. Several of "
                 "the sites are run in partnership with the city council.",
        "near": ["stafford", "nantwich", "manchester", "derby", "birmingham"],
        "venues": [
            {"name": "Ace Padel Stoke", "where": "Elder Road, ST6 2JF",
             "courts": "4 indoor courts: 3 doubles and 1 singles", "access": "Pay and play",
             "url": "https://playtomic.com/clubs/ace-padel-stoke", "link": "Book on Playtomic"},
            {"name": "Ace Padel Fenton", "where": "Fenton Manor Sports Complex, City Road, Fenton, ST4 2RR",
             "courts": "4 roofed outdoor courts", "access": "Pay and play",
             "url": "https://playtomic.com/clubs/ace-padel-fenton", "link": "Book on Playtomic"},
            {"name": "Powerleague Stoke Trentham Lakes", "where": "Dennis Violet Avenue, Trentham Lakes, ST4 4TN",
             "courts": "4 covered courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/powerleague-stoke-trentham-lakes", "link": "Book on Playtomic"},
            {"name": "Ace Padel Milton", "where": "Hardman Centre, Millrise Road, Milton, ST2 7DW",
             "courts": "3 outdoor courts", "access": "Pay and play, memberships available",
             "url": "https://playtomic.com/clubs/ace-padel-milton", "link": "Book on Playtomic"},
            {"name": "M Club Spa and Fitness", "open": False, "where": "Parklands, Newcastle Road, ST4 6NW",
             "courts": "5 covered courts planned", "access": "Check with the club",
             "url": "https://playtomic.com/clubs/m-club-spa-and-fitness", "link": "Playtomic listing",
             "note": "Listed as coming soon when we checked. Confirm before travelling."},
        ],
    },
    {
        "slug": "preston", "name": "Preston", "region": "Lancashire",
        "intro": "Preston has indoor clubs in Fulwood and the city centre, outdoor pay-and-play courts at a "
                 "leisure centre in Ribbleton and a club at Broughton, just north of the city.",
        "near": ["blackpool", "blackburn", "bolton", "manchester", "liverpool"],
        "venues": [
            {"name": "Performance Padel", "where": "1 Belgrave Court, Caxton Road, Fulwood, PR2 9ZB",
             "courts": "4 indoor courts", "access": "Pay and play",
             "url": "https://playtomic.com/clubs/performance-padel", "link": "Book on Playtomic"},
            {"name": "Just Padel Preston", "where": "Corporation Street, PR1 2UQ",
             "courts": "2 indoor courts", "access": "Pay and play, memberships available",
             "url": "https://playtomic.com/clubs/just-padel-preston", "link": "Book on Playtomic"},
            {"name": "Fr Padel", "where": "Unit 2, Parker Street, PR2 2AH",
             "courts": "Courts listed on Playtomic", "access": "Pay and play",
             "url": "https://playtomic.com/clubs/fr-padel", "link": "Book on Playtomic"},
            {"name": "Game4Padel at West View Leisure Centre", "where": "Ribbleton Lane, PR1 5EP",
             "courts": "2 outdoor courts", "access": "Open to all, with member discounts",
             "url": "https://matchi.se/facilities/game4padelwestviewleisure", "link": "Book on Matchi"},
            {"name": "Broughton Padel", "where": "26 Whittingham Lane, Broughton, PR3 5DA",
             "courts": "Floodlit courts", "access": "Open to members and non-members",
             "url": "https://clubspark.lta.org.uk/BroughtonPadel/Index/a4d6433b-02c0-4808-adc2-7008f33cff19", "link": "Club page"},
        ],
    },
    {
        "slug": "coventry", "name": "Coventry", "region": "West Midlands",
        "intro": "Coventry has an indoor padel centre on the northern edge of the city and a pay-and-play court "
                 "at a long-established sports club on Binley Road. More courts have been proposed at a health club.",
        "near": ["birmingham", "warwick", "nuneaton", "leicester", "northampton"],
        "venues": [
            {"name": "Padel Studios Coventry", "where": "Unit B6, Paragon Way, CV7 9QS",
             "courts": "3 indoor panoramic courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/padel-studios-coventry", "link": "Book on Playtomic",
             "note": "Shown on Playtomic as Padel Haus Studios - Coventry when we checked in December 2026."},
            {"name": "Coventry and North Warwickshire Sports Club", "where": "Binley Road, CV3 1HB",
             "courts": "1 court", "access": "Open to members and non-members",
             "url": "https://cnwsc.co.uk/padel", "link": "Club page"},
            {"name": "David Lloyd Coventry (planned)", "open": False, "where": "Abbey Road, Coventry",
             "courts": "5 floodlit courts proposed, 2 of them covered", "access": "David Lloyd members",
             "url": "https://www.placemidlands.co.uk/coventry-fitness-club-lodges-padel-court-plan/", "link": "Read about the plans",
             "note": "Planning application reported in January 2026. The club's own facilities page did not mention padel in December 2026, so this is not confirmed as open."},
        ],
    },
    {
        "slug": "warrington", "name": "Warrington", "region": "Cheshire",
        "intro": "Warrington sits between Liverpool and Manchester and has courts on both sides of the town: at "
                 "a golf and sports village on Widnes Road to the west and at a tennis club in Grappenhall to the "
                 "south. Covered courts in Birchwood were due to open in mid-December 2026.",
        "near": ["liverpool", "manchester", "st-helens", "wigan", "chester", "bolton"],
        "venues": [
            {"name": "On Padel at T1 Golf Sports Village", "where": "1 Widnes Road, WA5 2UW",
             "courts": "2 courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/on-padel-t1-golf-sports-village", "link": "Book on Playtomic"},
            {"name": "Game4Padel at Grappenhall Village LTC", "where": "Stockton Lane, Grappenhall, WA4 3HQ",
             "courts": "2 outdoor courts", "access": "Open to members and non-members",
             "url": "https://www.matchi.se/facilities/game4padelgrappenhall", "link": "Book on Matchi"},
            {"name": "Soul Padel Birchwood", "open": False, "where": "Birchwood Community Hub, Benson Road, WA3 7PQ",
             "courts": "3 covered doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/soul-padel-warrington", "link": "Playtomic listing",
             "note": "Listed as opening on 14 December 2026 when we checked. Confirm before travelling."},
        ],
    },
    {
        "slug": "bolton", "name": "Bolton", "region": "Greater Manchester",
        "intro": "Bolton has three sizeable venues close to the town centre: two indoor clubs on business parks "
                 "and covered courts at a five-a-side centre in Leverhulme Park. All three take bookings from "
                 "non-members through Playtomic.",
        "near": ["manchester", "bury", "wigan", "rochdale", "blackburn", "preston", "warrington"],
        "venues": [
            {"name": "Just Padel Bolton", "where": "Bolton Central Business Park, Nelson Street, BL3 2JW",
             "courts": "8 indoor courts: 7 doubles and 1 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/just-padel-bolton", "link": "Book on Playtomic"},
            {"name": "Volt Padel Club", "where": "28 Hulme Street (off Lark Street), BL1 2UA",
             "courts": "6 indoor courts: 4 doubles and 2 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/volt-padel-club", "link": "Book on Playtomic"},
            {"name": "Powerleague Bolton", "where": "Long Lane, Leverhulme Park, BL2 6BZ",
             "courts": "4 covered doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/powerleague-bolton", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "chester", "name": "Chester", "region": "Cheshire",
        "intro": "Chester's padel is on the western side of the city. Two indoor clubs sit on the business "
                 "parks off Sealand Road, and there are outdoor courts at a golf academy on Chester Road, just "
                 "over the Welsh border at Bretton.",
        "near": ["warrington", "liverpool", "stoke-on-trent"],
        "venues": [
            {"name": "The Padel Club Chester", "where": "Minerva House, Minerva Avenue, CH1 4QL",
             "courts": "8 indoor courts: 7 doubles and 1 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/the-padel-club-chester", "link": "Book on Playtomic"},
            {"name": "Padel Sheds Chester", "where": "1 Matrix Court, CH1 4QX",
             "courts": "4 indoor doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/padel-sheds-chester", "link": "Book on Playtomic"},
            {"name": "Padel at CNW Golf Academy", "where": "Chester Road, Bretton, CH4 0DF",
             "courts": "2 outdoor doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/padel-at-cnw-golf-academy", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "wolverhampton", "name": "Wolverhampton", "region": "West Midlands",
        "intro": "Wolverhampton has an indoor club on an industrial park in the south of the city. The two "
                 "outdoor venues we list are just over the boundary in South Staffordshire, at Perton to the "
                 "west and Wombourne to the south-west.",
        "near": ["dudley", "birmingham", "stafford", "telford", "stoke-on-trent", "coventry"],
        "venues": [
            {"name": "Padel Warehouse 52", "where": "Unit 11, G5 Industrial Park, Spring Road, WV4 6JT",
             "courts": "3 indoor courts: 2 doubles and 1 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/padel-warehouse-52", "link": "Book on Playtomic"},
            {"name": "Bradshaws Padel", "where": "Wrottesley Park Road, Perton, WV6 7HL",
             "courts": "4 outdoor courts: 3 doubles and 1 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/bradshaws-padel", "link": "Book on Playtomic"},
            {"name": "Wombourne Padel", "where": "Smestow Bridge Industrial Estate, Bridgnorth Road, Wombourne, WV5 8AY",
             "courts": "4 outdoor doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/wombourne-padel", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "leicester", "name": "Leicester", "region": "Leicestershire",
        "intro": "The Leicester venues we have confirmed so far are small indoor clubs in villages outside the "
                 "city: one at Beeby to the north-east and one at Tur Langton, about 12 miles to the south-east "
                 "near Kibworth. Both are booked through Playtomic. A four-court covered venue is also planned "
                 "at Kirby Muxloe, west of the city.",
        "h1": "Padel courts near Leicester",
        "title": "Padel Courts Near Leicester: 2 Places to Play",
        "desc": "Where to play padel near Leicester: indoor courts at Beeby and Tur Langton in Leicestershire, with court details and booking links.",
        "near": ["nottingham", "derby", "coventry", "northampton"],
        "venues": [
            {"name": "The Rally Hub", "where": "Unit 1, Beeby Fields, Barkby Road, Beeby, LE7 3BQ",
             "courts": "1 indoor doubles court, at a centre that also has other racket sports", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/the-rally-hub", "link": "Book on Playtomic"},
            {"name": "Manor Padel Club", "where": "Manor Farm Rural Business Park, Main Street, Tur Langton, LE8 0PJ",
             "courts": "2 indoor doubles courts in converted barns", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/manor-padel-club", "link": "Book on Playtomic"},
            {"name": "Pulse Padel Leicester (planned)", "open": False, "where": "Alexandra Stone Works, Desford Lane, Kirby Muxloe, LE9 2BR",
             "courts": "4 covered courts planned", "access": "Check with the operator",
             "url": "https://pulsepadel.co.uk/venue/leicester/", "link": "Operator's page",
             "note": "Marked as coming soon on the operator's own page when we checked in December 2026, with opening expected in 2027. Not open yet."},
        ],
    },
    {
        "slug": "middlesbrough", "name": "Middlesbrough", "region": "Teesside",
        "intro": "Middlesbrough's padel courts are at the Tennis World centre off Marton Road, which is open to "
                 "non-members. The largest club on Teesside is a short drive away at Preston Farm in "
                 "Stockton-on-Tees, with eight indoor courts.",
        "near": ["hartlepool", "darlington", "york", "newcastle", "harrogate"],
        "venues": [
            {"name": "Tennis World Middlesbrough", "where": "Alan Peacock Way, off Marton Road, TS4 3SA",
             "courts": "3 doubles courts: 1 indoor and 2 roofed outdoor", "access": "Open to members and non-members, booked through Playtomic",
             "url": "https://playtomic.com/clubs/tennis-world-middlesbrough", "link": "Book on Playtomic"},
            {"name": "Padel Up Teesside", "where": "1B Opus Park, Lockheed Close, Preston Farm, Stockton-on-Tees, TS18 3BP",
             "courts": "8 indoor courts: 6 doubles and 2 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/padel-up-teesside", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "wigan", "name": "Wigan", "region": "Greater Manchester",
        "intro": "Wigan has one of the largest indoor padel clubs in the North West on an industrial estate "
                 "south-west of the town centre, a smaller club at the Cotton Works and courts at the town's "
                 "long-established sports club on Parsons Walk. The council has also announced covered courts "
                 "at Robin Park.",
        "near": ["bolton", "st-helens", "warrington", "preston", "manchester", "liverpool"],
        "venues": [
            {"name": "Velocity Padel Wigan", "where": "Caxton Close, Wheatlea Industrial Estate, WN3 6XU",
             "courts": "12 indoor courts: 9 doubles and 3 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/velocity-padel-wigan", "link": "Book on Playtomic"},
            {"name": "Padel Parx Wigan", "where": "The Cotton Works, Pottery Terrace Lane, WN3 5AW",
             "courts": "3 courts: 2 doubles and 1 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/cfe5ef98-cecc-4e19-9ac2-c6bf26744634", "link": "Book on Playtomic"},
            {"name": "Wigan Sports Club", "where": "Parsons Walk, WN1 1RU",
             "courts": "3 doubles courts, described by the club as covered", "access": "Booked through Playtomic",
             "url": "https://playtomic.com/clubs/wigan-sports-club", "link": "Book on Playtomic",
             "note": "Shown on Playtomic with a soft launch offer when we checked in December 2026."},
            {"name": "Soul Padel at Robin Park (planned)", "open": False, "where": "Robin Park Leisure Centre, Wigan",
             "courts": "6 covered courts planned", "access": "Check with the operator",
             "url": "https://www.wigan.gov.uk/News/Articles/2026/March/What-a-racket-New-padel-and-tennis-courts-coming-to-Wigan.aspx", "link": "Council announcement",
             "note": "Announced by Wigan Council in March 2026, with opening expected in the autumn. We could not confirm it had opened in December 2026."},
        ],
    },
    {
        "slug": "blackburn", "name": "Blackburn", "region": "Lancashire",
        "intro": "Blackburn has two large indoor clubs, both on the eastern side of the town close to the M65: "
                 "nine courts on Haslingden Road and six at the Peel Centre retail park at Whitebirk.",
        "near": ["preston", "burnley", "bolton", "blackpool"],
        "venues": [
            {"name": "Slazenger Padel Clubs Blackburn", "where": "Haslingden Road, BB1 2EE",
             "courts": "9 indoor doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/slazenger-padel-clubs-blackburn", "link": "Book on Playtomic"},
            {"name": "ClubHouse Blackburn", "where": "Unit 1, Peel Centre, Whitebirk Drive, BB1 3HT",
             "courts": "6 indoor courts: 5 doubles and 1 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/clubhouse-blackburn", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "blackpool", "name": "Blackpool", "region": "Lancashire",
        "intro": "Padel on the Fylde coast is split between Blackpool and Lytham St Annes. There is an indoor "
                 "club at Squires Gate in the south of Blackpool, another indoor club on the Queensway estate "
                 "in St Annes, and floodlit outdoor courts in Lowther Gardens on the Lytham seafront.",
        "title": "Padel Courts in Blackpool and Lytham St Annes: 3 Places to Play",
        "desc": "Where to play padel in Blackpool and Lytham St Annes: indoor clubs at Squires Gate and Queensway and outdoor courts at Lowther Gardens, with booking links.",
        "near": ["preston", "blackburn", "bolton"],
        "venues": [
            {"name": "Just Padel Blackpool", "where": "Unit 1C, Squires Gate Business Park, FY4 3RN",
             "courts": "6 indoor doubles courts listed on Playtomic", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/just-padel-blackpool", "link": "Book on Playtomic"},
            {"name": "Ace Padel Lytham St Annes", "where": "Queensway Industrial Estate, Scafell Road, Lytham St Annes, FY8 3HE",
             "courts": "5 indoor courts: 4 doubles and 1 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/ace-padel-lytham-st-annes", "link": "Book on Playtomic"},
            {"name": "Atmos Padel Lowther Gardens", "where": "Lowther Gardens, West Beach, Lytham, FY8 5QQ",
             "courts": "4 outdoor floodlit courts: 3 doubles and 1 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/atmos-padel-lowther-gardens", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "telford", "name": "Telford", "region": "Shropshire",
        "intro": "Telford has a six-court indoor club on the Halesfield industrial estate in the south of the "
                 "town and two canopy-covered courts on Church Street in the north-east. Both take bookings "
                 "through Playtomic.",
        "near": ["shrewsbury", "wolverhampton", "stoke-on-trent", "birmingham"],
        "venues": [
            {"name": "Padel + Play Telford", "where": "Halesfield Point, Halesfield 20, TF7 4QU",
             "courts": "6 indoor courts: 5 doubles and 1 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/padel-play-telford", "link": "Book on Playtomic"},
            {"name": "CPadel Telford and Wrekin", "where": "Church Street, TF2 9LU",
             "courts": "2 roofed outdoor doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/cpadel-telford-wrekin", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "northampton", "name": "Northampton", "region": "Northamptonshire",
        "intro": "Northampton has a nine-court indoor club on a business park west of the town centre, a "
                 "court at the county lawn tennis club and roofed courts at a golf club in Church Brampton, "
                 "a few miles to the north-west.",
        "near": ["leicester", "coventry"],
        "venues": [
            {"name": "Padel Power", "where": "Unit 1, Kingsfield Business Park, Gladstone Road, NN5 7PP",
             "courts": "9 indoor courts: 7 doubles and 2 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/padelpower", "link": "Book on Playtomic"},
            {"name": "Brampton Heath Golf and Padel", "where": "Sandy Lane, Church Brampton, NN6 8AX",
             "courts": "4 roofed outdoor doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/en/clubs/brampton-heath-golf-and-padel", "link": "Book on Playtomic"},
            {"name": "Northampton County Lawn Tennis and Padel Club", "where": "54b Church Way, NN3 3BX",
             "courts": "1 outdoor doubles court", "access": "Booked through Playtomic",
             "url": "https://playtomic.com/northampton-county-lawn-tennis-club/bcb8346f-c37a-41da-a024-c2cb8fa9e6a9", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "burnley", "name": "Burnley", "region": "Lancashire",
        "intro": "Burnley and neighbouring Pendle have two large indoor clubs a few miles apart: ten courts "
                 "on Widow Hill Road on the north-east side of Burnley and six at Brierfield, between Burnley "
                 "and Nelson. Burnley Council has also proposed covered courts in Towneley Park.",
        "near": ["blackburn", "preston", "rochdale", "bradford"],
        "venues": [
            {"name": "Burnley Padel Club", "where": "Unit 1, Widow Hill Road, BB10 2TJ",
             "courts": "10 indoor courts: 9 doubles and 1 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/burnley-padel-club", "link": "Book on Playtomic"},
            {"name": "Pendle Padel Club", "where": "1 Lindred Road, Brierfield, BB9 5SR",
             "courts": "6 indoor courts: 5 doubles and 1 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/en/clubs/pendle-padel-club", "link": "Book on Playtomic"},
            {"name": "Towneley Park (planned)", "open": False, "where": "Causeway End, Towneley Park, Burnley",
             "courts": "3 covered courts proposed", "access": "Check with the council",
             "url": "https://www.central.radio/news/east-lancashire-news/padel-courts-planned-for-burnley-park/", "link": "Read about the plans",
             "note": "Proposed by Burnley Council in March 2026 and subject to planning permission. Not confirmed as open."},
        ],
    },
    {
        "slug": "rochdale", "name": "Rochdale", "region": "Greater Manchester",
        "intro": "Rochdale has a ten-court indoor club at Belfield, east of the town centre, and a smaller "
                 "club at Caldershaw Business Park on Rooley Moor Road to the north-west. Both take "
                 "bookings through Playtomic.",
        "near": ["manchester", "bury", "oldham", "bolton", "burnley", "huddersfield"],
        "venues": [
            {"name": "Carbon Padel Club Rochdale", "where": "Unit 1, Belfield Hall Farm, Albert Royds Street, OL16 5AA",
             "courts": "10 indoor courts: 8 doubles and 2 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/carbon-padel-club-rochdale", "link": "Book on Playtomic"},
            {"name": "The Padel Spot", "where": "Unit 1, Ormerod House, Caldershaw Business Park, Rooley Moor Road, OL12 7LQ",
             "courts": "3 indoor doubles courts and 1 outdoor singles court", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/the-padel-spot", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "darlington", "name": "Darlington", "region": "County Durham",
        "intro": "Darlington has a seven-court indoor club on Blackett Road, off Haughton Road, and four "
                 "floodlit outdoor courts at Darlington Rugby Club's Blackwell Meadows ground on the "
                 "south side of the town.",
        "near": ["durham", "middlesbrough", "newcastle", "york", "harrogate"],
        "venues": [
            {"name": "Pure Padel Darlington", "where": "Blackett Road, off Haughton Road, DL1 2BJ",
             "courts": "7 indoor doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/pure-padel-darlington", "link": "Book on Playtomic"},
            {"name": "Atmos Padel Darlington", "where": "Darlington RFC, Blackwell Meadows, Grange Road, DL1 5NR",
             "courts": "4 outdoor floodlit courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/atmos-padel-darlington", "link": "Book on Playtomic",
             "note": "Darlington Council's sports directory lists these courts as Padel Project Darlington."},
        ],
    },
    {
        "slug": "burton-upon-trent", "name": "Burton upon Trent", "region": "Staffordshire",
        "intro": "Burton has padel courts at the council-owned Shobnall Leisure Complex, west of the town "
                 "centre, and outdoor courts at a golf and country club in Branston to the south-west.",
        "near": ["lichfield", "derby", "stoke-on-trent", "stafford", "leicester", "birmingham"],
        "venues": [
            {"name": "Shobnall Leisure Complex", "where": "Shobnall Road, DE14 2BB",
             "courts": "3 courts, built in place of three of the centre's tennis courts", "access": "Pay and play",
             "url": "https://playtomic.com/clubs/shobnall-leisure-complex", "link": "Book on Playtomic",
             "note": "Opened in March 2026. The centre is run by Everyone Active."},
            {"name": "Branston Golf and Country Club", "where": "Burton Road, Branston, DE14 3DP",
             "courts": "3 outdoor doubles courts", "access": "Booked through Playtomic",
             "url": "https://playtomic.com/clubs/80f9247d-9f59-4d81-9f5e-c7c15b06ed24", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "solihull", "name": "Solihull", "region": "West Midlands",
        "intro": "Solihull has roofed courts at a cricket club on Streetsbrook Road in Shirley and floodlit "
                 "courts at a long-established racket sports club on Sharmans Cross Road. Both offer pay and play.",
        "near": ["birmingham", "coventry", "wolverhampton"],
        "venues": [
            {"name": "Pure Padel Solihull", "where": "Moseley Cricket Club, Streetsbrook Road, Shirley, B90 3PE",
             "courts": "4 doubles courts: 3 roofed and 1 open-air", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/pure-padel-solihull", "link": "Book on Playtomic"},
            {"name": "Solihull Arden Club", "where": "Sharmans Cross Road, B91 1RG",
             "courts": "3 floodlit courts", "access": "Pay and play and club members",
             "url": "https://solihullarden.co.uk/padel/", "link": "Club page"},
        ],
    },
    {
        "slug": "oldham", "name": "Oldham", "region": "Greater Manchester",
        "intro": "Oldham has two small indoor venues about a mile apart on the south side of the town "
                 "centre: a multi-sport club on Park Road and a single-court venue at Belgrave Mill. "
                 "Both take bookings through Playtomic.",
        "near": ["manchester", "rochdale", "huddersfield", "bolton"],
        "venues": [
            {"name": "Park Padel Sports Club", "where": "36 Park Road, OL8 1DB",
             "courts": "3 indoor courts: 2 doubles and 1 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/park-padel-sports-club", "link": "Book on Playtomic",
             "note": "A multi-sport venue that also lists badminton, table tennis and cricket."},
            {"name": "Padel Inn Oldham", "where": "Unit 6, Belgrave Mill, Honeywell Lane, OL8 2JP",
             "courts": "1 indoor doubles court", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/padel-inn-oldham", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "st-helens", "name": "St Helens", "region": "Merseyside",
        "intro": "St Helens has roofed courts at Queens Park, a five-court venue at Ruskin Drive Sports "
                 "Village in Dentons Green, and courts with retractable canopies at Newton-le-Willows on "
                 "the eastern edge of the borough. All three take bookings through Playtomic.",
        "near": ["liverpool", "wirral", "warrington", "wigan"],
        "venues": [
            {"name": "Soul Padel St Helens", "where": "Queens Park, Boundary Road, WA10 2LT",
             "courts": "4 covered doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/st-helens", "link": "Book on Playtomic"},
            {"name": "Centre Court Padel", "where": "Ruskin Drive Sports Village, Dentons Green, WA10 6RP",
             "courts": "5 doubles courts: 2 covered and 3 outdoor", "access": "Booked through Playtomic",
             "url": "https://playtomic.com/clubs/centre-court-padel", "link": "Book on Playtomic"},
            {"name": "VIP Padel Newton-le-Willows", "where": "Crow Lane East, Newton-le-Willows, WA12 9XE",
             "courts": "3 outdoor doubles courts, each with a retractable canopy", "access": "Booked through Playtomic",
             "url": "https://playtomic.com/clubs/vip-padel-newton-le-willows", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "macclesfield", "name": "Macclesfield", "region": "Cheshire",
        "intro": "Macclesfield's padel courts are outdoors and north of the town: three at a golf and "
                 "health club in Tytherington and four at a golf centre in Adlington, towards Poynton. "
                 "Both are booked through Playtomic.",
        "near": ["wilmslow", "manchester", "stoke-on-trent", "nantwich", "warrington"],
        "venues": [
            {"name": "The Tytherington Club", "where": "Dorchester Way, Tytherington, SK10 2JP",
             "courts": "3 outdoor doubles courts", "access": "Booked through Playtomic",
             "url": "https://playtomic.com/clubs/the-tytherington-club", "link": "Book on Playtomic"},
            {"name": "Adlington Padel", "where": "Adlington Golf Centre, Adlington, SK10 4NG",
             "courts": "4 outdoor doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/adlington-padel", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "nantwich", "name": "Nantwich", "region": "Cheshire",
        "intro": "Nantwich has two outdoor venues that also serve Crewe, a few miles away: four courts "
                 "at Barony Park on the north side of the town and three at Crewe Vagrants Sports Club "
                 "on Newcastle Road to the south-east. Both are booked through Playtomic.",
        "h1": "Padel courts in Nantwich and Crewe",
        "title": "Padel Courts in Nantwich and Crewe: 2 Places to Play",
        "desc": "Where to play padel in Nantwich and near Crewe: outdoor courts at the Barony and at Crewe Vagrants Sports Club, with court details and booking links.",
        "near": ["chester", "stoke-on-trent", "macclesfield", "telford"],
        "venues": [
            {"name": "Everybody Padel at The Barony", "where": "Barony Road, CW5 5QY",
             "courts": "4 outdoor doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/everybody-padel-the-barony", "link": "Book on Playtomic"},
            {"name": "Cheshire Padel at Crewe Vagrants Sports Club", "where": "Newcastle Road, CW5 7EP",
             "courts": "3 outdoor doubles courts", "access": "Booked through Playtomic",
             "url": "https://playtomic.com/clubs/cheshire-padel-crewe-vagrants-sports-club", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "durham", "name": "Durham", "region": "County Durham",
        "intro": "Durham has a nine-court indoor club on the Belmont Industrial Estate, on the east side "
                 "of the city near the A1(M), and a two-court indoor club at Thinford Park, about five "
                 "miles to the south near Spennymoor. Both take bookings through Playtomic.",
        "near": ["newcastle", "darlington", "hartlepool", "middlesbrough"],
        "venues": [
            {"name": "True Padel Durham", "where": "New Ferens Park, Belmont Industrial Estate, DH1 1HP",
             "courts": "9 indoor doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/true-padel-durham", "link": "Book on Playtomic"},
            {"name": "DHM Padel", "where": "Unit 16, Thinford Park, Thinford, DH6 5JQ",
             "courts": "2 indoor doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/dhm-padel", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "wirral", "name": "Wirral", "region": "Merseyside",
        "intro": "The Wirral has an indoor club in Wallasey and a mix of roofed and open courts at a health "
                 "club in Bromborough. Oxton Cricket Club in Birkenhead has also built two outdoor courts, "
                 "which we have not yet been able to confirm as open.",
        "h1": "Padel courts on the Wirral",
        "title": "Padel Courts on the Wirral: Wallasey, Bromborough and Birkenhead",
        "desc": "Where to play padel on the Wirral: an indoor club in Wallasey, roofed and outdoor courts in Bromborough and new courts in Birkenhead, with court details and booking links.",
        "near": ["liverpool", "chester", "st-helens", "warrington"],
        "venues": [
            {"name": "Padel Republic Wirral", "where": "16 Kelvinside, Wallasey, CH44 7JY",
             "courts": "4 indoor courts: 3 doubles and 1 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/padel-republic-wallasey", "link": "Book on Playtomic"},
            {"name": "Village Health and Wellness Club Wirral", "where": "Pool Lane, Bromborough, CH62 4UE",
             "courts": "5 floodlit courts: 3 roofed and 2 outdoor", "access": "Booked through Playtomic",
             "url": "https://playtomic.com/clubs/village-gym-wirall", "link": "Book on Playtomic"},
            {"name": "Oxton Padel", "open": False, "where": "Oxton Cricket Club, Townfield Lane, Birkenhead, CH43 2LH",
             "courts": "2 outdoor courts", "access": "Members and non-members, booked through Playtomic",
             "url": "https://www.oxtoncricketclub.com/padel", "link": "Club page",
             "note": "The club said in January 2026 that its two courts would open in the spring, and it has a Playtomic booking page. We could not confirm the opening from the club's own pages in December 2026, so check before travelling."},
        ],
    },
    {
        "slug": "bury", "name": "Bury", "region": "Greater Manchester",
        "intro": "The borough of Bury has two venues with roofed courts rather than a fully indoor club: five "
                 "covered courts at Radcliffe, to the south of the town, and two at Holcombe Brook Sports "
                 "Club near Ramsbottom, to the north. Both are booked through Playtomic.",
        "near": ["manchester", "bolton", "rochdale", "oldham", "burnley"],
        "venues": [
            {"name": "Heart of Padel", "where": "Padel House, Eton Hill Road, Radcliffe, M26 2ZT",
             "courts": "5 covered doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/heart-of-padel", "link": "Book on Playtomic"},
            {"name": "Holcombe Brook Sports Club", "where": "Hazel Hall Lane, off Longsight Road, Ramsbottom, BL0 9FS",
             "courts": "2 covered, floodlit doubles courts", "access": "Booked through Playtomic",
             "url": "https://playtomic.com/clubs/holcombe-brook-sports-club", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "hartlepool", "name": "Hartlepool", "region": "Teesside",
        "intro": "Hartlepool has two padel clubs in industrial units on the south side of the town, one off "
                 "Tofts Road East and one on the Park View Industrial Estate. Both take bookings through "
                 "Playtomic and open early and close late.",
        "near": ["middlesbrough", "durham", "darlington", "newcastle"],
        "venues": [
            {"name": "Padel at the Toolroom", "where": "Unit 12, Hunter House Industrial Estate, Tofts Road East, TS25 2BE",
             "courts": "Indoor singles and doubles courts, plus a junior court", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/padel-at-the-toolroom", "link": "Book on Playtomic"},
            {"name": "Vida Del Padel Hartlepool", "where": "Unit 13, Park View Industrial Estate, TS25 1PE",
             "courts": "3 courts, 1 of them a singles court", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/vida-del-padel-hartlepool", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "shrewsbury", "name": "Shrewsbury", "region": "Shropshire",
        "intro": "Shrewsbury's public padel courts are at Shrewsbury School, on the south-west side of the "
                 "town, where three outdoor courts are booked through Playtomic. The David Lloyd club on "
                 "Sundorne Road also has three courts for its members.",
        "near": ["telford", "wolverhampton", "nantwich", "chester"],
        "venues": [
            {"name": "Shrewsbury School Padel Centre", "where": "Shrewsbury School, SY3 8SE",
             "courts": "3 outdoor doubles courts", "access": "Booked through Playtomic",
             "url": "https://playtomic.com/clubs/shrewsbury-school", "link": "Book on Playtomic"},
            {"name": "David Lloyd Shrewsbury", "where": "Sundorne Road, SY1 4RG",
             "courts": "3 outdoor courts, 1 of them under cover", "access": "David Lloyd members, booked in the club app",
             "url": "https://www.davidlloyd.co.uk/clubs/shrewsbury/club-facilities/racquets/", "link": "Club page"},
        ],
    },
    {
        "slug": "worcester", "name": "Worcester", "region": "Worcestershire",
        "intro": "Worcester has two indoor venues in St John's, on the west side of the river, a short "
                 "distance apart: a four-court club at Bromyard Business Park and four courts inside the "
                 "D1 gym on Bromyard Road. Both are booked through Playtomic.",
        "near": ["kidderminster", "stratford-upon-avon", "birmingham", "solihull", "wolverhampton", "telford"],
        "venues": [
            {"name": "Padel + Play Worcester", "where": "Unit 8, Bromyard Business Park, WR2 5XU",
             "courts": "4 indoor doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/padel-play-worcester/1025efc8-e777-4a9d-84d1-585daa8bafb3", "link": "Book on Playtomic"},
            {"name": "D1 Padel", "where": "D1 Gyms, Bromyard Road, WR2 5HN",
             "courts": "4 indoor doubles courts", "access": "Non-members welcome, booked through Playtomic",
             "url": "https://playtomic.com/clubs/d1-padel", "link": "Book on Playtomic",
             "note": "The courts are inside a gym, and court times for non-members can differ from gym hours. Check the booking page."},
        ],
    },
    {
        "slug": "altrincham", "name": "Altrincham", "region": "Greater Manchester",
        "intro": "Altrincham's padel courts are at two country clubs on the edge of the town. Dunham Forest, "
                 "to the west, takes bookings from visitors. Hale Country Club in Timperley is for members "
                 "and their guests. All of the courts are outdoors.",
        "near": ["manchester", "wilmslow", "warrington", "macclesfield", "bolton"],
        "venues": [
            {"name": "Padel at Dunham Forest Golf and Country Club", "where": "Oldfield Lane, WA14 4TY",
             "courts": "3 outdoor doubles courts", "access": "Visitors welcome, booked through Playtomic",
             "url": "https://playtomic.com/clubs/padel-at-dunham-forest-golf-country-club", "link": "Book on Playtomic"},
            {"name": "Padel at Hale Country Club", "where": "Clay Lane, Timperley, WA15 7AF",
             "courts": "2 outdoor doubles courts", "access": "Members and their guests, booked through Playtomic",
             "url": "https://www.halecountryclub.co.uk/fitness/padel", "link": "Club page"},
        ],
    },
    {
        "slug": "wilmslow", "name": "Wilmslow", "region": "Cheshire",
        "intro": "Wilmslow has four outdoor courts at a club beside the A34 Handforth bypass, and two more "
                 "courts at the leisure centre on Rectory Fields, one of them covered. Both are booked "
                 "through Playtomic.",
        "near": ["macclesfield", "altrincham", "manchester", "nantwich"],
        "venues": [
            {"name": "The Padel Club Wilmslow", "where": "A34 Handforth Bypass, SK9 3PE",
             "courts": "4 outdoor doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/the-padel-club-wilmslow", "link": "Book on Playtomic"},
            {"name": "Everybody Padel Wilmslow", "where": "Wilmslow Leisure Centre, Rectory Fields, SK9 1BU",
             "courts": "2 courts: 1 covered and 1 outdoor", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/everybody-padel-wilmslow", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "nuneaton", "name": "Nuneaton", "region": "Warwickshire",
        "intro": "Nuneaton has two indoor clubs in industrial units, one on each side of the town: eight "
                 "courts at Century Park to the west and four at Finch Way to the east. Both are booked "
                 "through Playtomic.",
        "near": ["coventry", "warwick", "leicester", "birmingham", "burton-upon-trent"],
        "venues": [
            {"name": "Core Padel Nuneaton", "where": "Units 1 to 5, Century Park, Ballin Road, CV10 9GA",
             "courts": "8 indoor courts: 7 doubles and 1 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/core-padel-nuneaton", "link": "Book on Playtomic"},
            {"name": "Padel Haus Studios Nuneaton", "where": "Units 2 and 3, Finch Way, CV11 6TQ",
             "courts": "4 indoor doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/padel-haus-studios-nuneaton", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "warwick", "name": "Warwick", "region": "Warwickshire",
        "intro": "Warwick has an indoor club with three courts on Welton Road, close to the A46, which "
                 "also suits players from Leamington Spa. A golf and country club at Leek Wootton, north "
                 "of the town, has three outdoor courts for its members and their guests.",
        "near": ["stratford-upon-avon", "coventry", "solihull", "nuneaton", "birmingham", "northampton"],
        "venues": [
            {"name": "Padel Squared", "where": "Unit B, Welton Road, CV34 5PZ",
             "courts": "3 indoor doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/padel-squared", "link": "Book on Playtomic"},
            {"name": "The Warwickshire", "where": "Leek Wootton, CV35 7QT",
             "courts": "3 outdoor floodlit courts", "access": "Members and their guests",
             "url": "https://www.theclubcompany.com/the-warwickshire/racquets", "link": "Club page"},
        ],
    },
    {
        "slug": "peterborough", "name": "Peterborough", "region": "Cambridgeshire",
        "intro": "Peterborough has a nine-court outdoor club at Lynch Wood, on the west side of the city, "
                 "and four covered courts at the five-a-side centre in Farcet, just to the south. Both are "
                 "booked through Playtomic.",
        "near": ["northampton", "leicester", "lincoln"],
        "venues": [
            {"name": "Padel Tree Peterborough", "where": "Peterborough Business Park, West Point, Lynch Wood, PE2 6FZ",
             "courts": "9 outdoor courts: 7 doubles and 2 singles", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/en/clubs/padel-tree-peterborough", "link": "Book on Playtomic"},
            {"name": "Powerleague Peterborough", "where": "Peterborough Road, Farcet, PE7 3BW",
             "courts": "4 covered doubles courts", "access": "Pay and play, booked through Playtomic",
             "url": "https://playtomic.com/clubs/powerleague-peterborough", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "stratford-upon-avon", "name": "Stratford-upon-Avon", "region": "Warwickshire",
        "intro": "Stratford-upon-Avon has a five-court indoor club off Alcester Road, on the west side of the "
                 "town, and three outdoor courts at Stratford Leisure Centre near the town centre. Both are "
                 "booked through Playtomic.",
        "near": ["warwick", "solihull", "worcester", "coventry", "birmingham"],
        "venues": [
            {"name": "Padel + Play Stratford-upon-Avon", "where": "Drayton Manor Drive, Alcester Road, CV37 9RQ",
             "courts": "5 indoor doubles courts", "access": "Booked through Playtomic",
             "url": "https://playtomic.com/clubs/padel-play-stratford-upon-avon", "link": "Book on Playtomic"},
            {"name": "PadelStars Stratford-upon-Avon", "where": "Stratford Leisure Centre, CV37 6YX",
             "courts": "3 outdoor courts: 2 doubles and 1 singles", "access": "Booked through Playtomic",
             "url": "https://playtomic.com/clubs/padelstars-stratford-upon-avon", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "kidderminster", "name": "Kidderminster", "region": "Worcestershire",
        "intro": "Kidderminster has a four-court indoor club at Greenhills Park on Birmingham Road, and there "
                 "is a three-court indoor club in Stourport-on-Severn, a few miles to the south. Both are "
                 "booked through Playtomic.",
        "h1": "Padel courts in Kidderminster and Stourport",
        "title": "Padel Courts in Kidderminster and Stourport: 2 Places to Play",
        "desc": "Where to play padel in Kidderminster and Stourport-on-Severn: two indoor clubs, with court details and booking links.",
        "near": ["worcester", "dudley", "wolverhampton", "birmingham", "telford"],
        "venues": [
            {"name": "Pukka Padel Kidderminster", "where": "Greenhills Park, Birmingham Road, DY10 2SH",
             "courts": "4 indoor courts: 3 doubles and 1 singles", "access": "Booked through Playtomic",
             "url": "https://playtomic.com/clubs/pukkaa-padel-kidderminster", "link": "Book on Playtomic"},
            {"name": "Roscoes Padel Club", "where": "Cheapside, Stourport-on-Severn, DY13 9HT",
             "courts": "3 indoor doubles courts", "access": "Booked through Playtomic",
             "url": "https://playtomic.com/clubs/roscoes", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "lichfield", "name": "Lichfield", "region": "Staffordshire",
        "intro": "Lichfield's padel courts are in Beacon Park: three outdoor floodlit courts owned by the "
                 "district council, which opened in July 2026. The nearest indoor club is at Fazeley, on the "
                 "edge of Tamworth, with four courts. Both are booked through Playtomic.",
        "h1": "Padel courts in Lichfield and Tamworth",
        "title": "Padel Courts in Lichfield and Tamworth: 2 Places to Play",
        "desc": "Where to play padel in Lichfield and Tamworth: outdoor floodlit courts in Beacon Park and an indoor club at Fazeley, with court details and booking links.",
        "near": ["burton-upon-trent", "birmingham", "stafford", "nuneaton", "wolverhampton"],
        "venues": [
            {"name": "Padel in Beacon Park", "where": "Beacon Park, Greenhough Road, Lichfield, WS13 7AW",
             "courts": "3 outdoor floodlit courts", "access": "Pay and play with no membership needed, booked through Playtomic",
             "url": "https://playtomic.com/clubs/beacon-park-padel-courts", "link": "Book on Playtomic"},
            {"name": "Padel Warehouse 52 Tamworth", "where": "Unit N, Riverside Industrial Park, Fazeley, B78 3SD",
             "courts": "4 indoor courts: 3 doubles and 1 singles", "access": "Booked through Playtomic",
             "url": "https://playtomic.com/clubs/padel-warehouse-52-tamworth", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "dudley", "name": "Dudley", "region": "West Midlands",
        "intro": "The Black Country's first padel courts opened at Tipton Sports Academy in 2025, three "
                 "indoor courts run by Sandwell Leisure Trust. Dudley itself now has a four-court indoor "
                 "club in a unit off Hall Street. Both are booked through Playtomic.",
        "h1": "Padel courts in Dudley and Tipton",
        "title": "Padel Courts in Dudley and Tipton: 2 Indoor Places to Play",
        "desc": "Where to play padel in Dudley, Tipton and the Black Country: two indoor venues, with court details and booking links.",
        "near": ["wolverhampton", "birmingham", "kidderminster", "solihull"],
        "venues": [
            {"name": "Padel 7", "where": "Unit 2, Layland Drive, off Hall Street, Dudley, DY2 7BT",
             "courts": "4 indoor doubles courts", "access": "Booked through Playtomic",
             "url": "https://playtomic.com/clubs/padel-7-club", "link": "Book on Playtomic"},
            {"name": "Sandwell Padel", "where": "Tipton Sports Academy, Wednesbury Oak Road, Tipton, DY4 0BS",
             "courts": "3 indoor courts", "access": "Booked through Playtomic",
             "url": "https://playtomic.com/clubs/sandwell-padel", "link": "Book on Playtomic"},
        ],
    },
    {
        "slug": "stafford", "name": "Stafford", "region": "Staffordshire",
        "intro": "Stafford's padel courts are at Stafford Cricket and Hockey Club on Riverway, where there "
                 "are three floodlit courts. Seven miles north, Stone got its first padel club in December "
                 "2026, with two covered courts at Little Stoke Cricket Club.",
        "h1": "Padel courts in Stafford and Stone",
        "title": "Padel Courts in Stafford and Stone: 2 Places to Play",
        "desc": "Where to play padel in Stafford and Stone: floodlit courts at Stafford Cricket and Hockey Club and covered courts in Stone, with court details and booking links.",
        "near": ["stoke-on-trent", "lichfield", "wolverhampton", "telford", "burton-upon-trent"],
        "venues": [
            {"name": "Stafford Padel Club", "where": "Stafford Cricket and Hockey Club, Riverway, ST16 3WB",
             "courts": "3 floodlit courts", "access": "Booked through the Padel Mates app",
             "url": "https://staffordpadel.com/", "link": "Venue website"},
            {"name": "Serve Padel Club Stone", "where": "Little Stoke Cricket Club, Uttoxeter Road, Stone, ST15 8RA",
             "courts": "2 covered courts", "access": "Booked through Playtomic",
             "url": "https://playtomic.com/clubs/serve-padel-club-stone", "link": "Book on Playtomic"},
        ],
    },
]

GUIDES = [
    {
        "slug": "what-is-padel", "title": "What is padel? A beginner's guide",
        "desc": "What padel is, how it differs from other racket sports and why it is so easy to pick up.",
        "body": """
<p>Padel is a racket sport played in doubles on an enclosed court about a third of the size of a tennis court. The court is 20 metres long and 10 metres wide, with glass walls at the back and metal mesh along the sides. The walls are part of the game: after the ball bounces on your side, you can let it rebound off the glass and then play it.</p>
<h2>Why people take to it quickly</h2>
<p>The racket is solid, with no strings, and has a short handle, so it is much easier to control than a tennis racket. The serve is underarm. The court is small, so rallies last longer and beginners spend more time hitting the ball and less time fetching it. Most people can play a proper game within their first hour.</p>
<h2>Where it came from</h2>
<p>Padel started in Mexico in 1969 and became hugely popular in Spain and Argentina before spreading across Europe. In Britain the number of courts has grown from a few dozen to well over a thousand in a handful of years.</p>
<h2>What a session looks like</h2>
<ul>
<li>Four players, two on each side. Singles courts exist but are less common.</li>
<li>Courts are usually booked for 60 or 90 minutes and the cost is split four ways.</li>
<li>Most clubs hire rackets and sell balls, so you can turn up in sports kit and trainers.</li>
<li>Many clubs run social sessions where you book a single place and get mixed in with other players.</li>
</ul>
<p>Ready to try it? <a href="/padel-courts/">Find a court near you</a>, or read the <a href="/guides/padel-rules/">rules and scoring guide</a> first.</p>
"""},
    {
        "slug": "padel-rules", "title": "Padel rules and scoring explained",
        "desc": "The rules of padel in plain English: serving, scoring, walls and the common faults.",
        "body": """
<p>If you can score a tennis match, you can score padel. The differences are the underarm serve and the walls.</p>
<h2>Scoring</h2>
<p>Points run 15, 30, 40, game. Six games win a set, with a tie-break at six games all, and matches are best of three sets. At deuce, many clubs and competitions play a "golden point": one deciding point, with the receiving pair choosing which side to receive on. Our post on <a href="/blog/padel-golden-point-star-point/">golden point and star point</a> explains the options.</p>
<h2>Serving</h2>
<ul>
<li>Stand behind the service line, bounce the ball and hit it underarm, at or below waist height.</li>
<li>Serve diagonally into the opposite service box.</li>
<li>You get two serves, as in tennis.</li>
<li>If the serve bounces in the box and then hits the side wire fence, it is a fault. If it hits the glass after bouncing, it is in play.</li>
</ul>
<h2>During the rally</h2>
<ul>
<li>The ball may bounce once on your side. After that bounce it can hit any wall and still be played.</li>
<li>You can volley, except when returning serve.</li>
<li>Your shot must land on the opponents' ground before touching their walls. Hitting their wall or fence on the full loses the point.</li>
<li>You may play the ball off your own glass wall to send it back over the net.</li>
</ul>
<h2>How you lose a point</h2>
<ul>
<li>The ball bounces twice on your side.</li>
<li>You hit the ball into the net, or out on the full.</li>
<li>You or your racket touch the net while the ball is in play.</li>
<li>The ball hits you or your partner.</li>
</ul>
<p>That covers everything you need for a social game. For more detail on the serve, read <a href="/blog/padel-serve-rules/">padel serve rules explained</a>. Next: <a href="/guides/padel-vs-tennis/">how padel compares with tennis</a>.</p>
"""},
    {
        "slug": "padel-vs-tennis", "title": "Padel vs tennis: the main differences",
        "desc": "How padel differs from tennis in court size, equipment, serving and the way points are played.",
        "body": """
<p>Padel borrows its scoring from tennis and its walls from squash. Here is how the two compare.</p>
<table>
<thead><tr><th></th><th>Padel</th><th>Tennis</th></tr></thead>
<tbody>
<tr><th>Court</th><td>20 m by 10 m, enclosed by glass and mesh</td><td>About 23.8 m by 11 m for doubles, open</td></tr>
<tr><th>Players</th><td>Almost always doubles</td><td>Singles or doubles</td></tr>
<tr><th>Racket</th><td>Solid, perforated, no strings, short handle</td><td>Strung, longer handle</td></tr>
<tr><th>Ball</th><td>Similar to a tennis ball with slightly less pressure</td><td>Standard tennis ball</td></tr>
<tr><th>Serve</th><td>Underarm, after a bounce</td><td>Overarm</td></tr>
<tr><th>Walls</th><td>In play after the ball bounces</td><td>None</td></tr>
<tr><th>Scoring</th><td>Same as tennis, often with a golden point at deuce</td><td>15, 30, 40, game</td></tr>
</tbody>
</table>
<h2>What that means when you play</h2>
<p>Power matters less in padel. A hard smash often rebounds off the back glass and gives the other pair an easy ball, so placement, lobs and patience win more points than pace. The net is where points are won, and good pairs move forward and back together.</p>
<h2>Is it easier than tennis?</h2>
<p>It is easier to start. The underarm serve and the shorter racket remove the two things tennis beginners struggle with most. It is still hard to play well: reading the ball off the glass takes practice, and tennis players usually need a few sessions to stop swinging too big.</p>
<p>Three padel courts fit in the space of one tennis court, which is one reason so many tennis and sports clubs are adding them. <a href="/padel-courts/">See where you can play</a>.</p>
"""},
    {
        "slug": "first-padel-game-what-to-bring", "title": "Your first padel game: what to wear and bring",
        "desc": "A short checklist for your first padel session, from shoes to rackets and balls.",
        "body": """
<p>You need very little for a first game. Most clubs hire rackets, and everything else is ordinary sports kit.</p>
<h2>The checklist</h2>
<ul>
<li><strong>Shoes:</strong> trainers with good grip. Padel courts are artificial grass with sand, so tennis or padel shoes with a herringbone sole are ideal. Running shoes will do for a first go, but they give less sideways support.</li>
<li><strong>Clothes:</strong> shorts or leggings and a T-shirt. Take a layer for outdoor or covered courts in winter.</li>
<li><strong>Racket:</strong> hire one at the club for your first few sessions.</li>
<li><strong>Balls:</strong> some clubs include them and some sell them at reception. Check when you book.</li>
<li><strong>Water:</strong> a 90-minute session is more of a workout than it looks.</li>
</ul>
<h2>Before you go</h2>
<ul>
<li>Book the court in advance. Evening and weekend slots fill up quickly at most clubs.</li>
<li>Many venues use the Playtomic app for booking and for splitting the cost between four players.</li>
<li>Arrive ten minutes early to sort out racket hire and warm up.</li>
<li>If you do not have four players, look for a beginner social or an introduction session.</li>
</ul>
<h2>On court</h2>
<p>Always use the wrist strap on the racket. It is a rule, and it stops the racket flying across a small court. Start by keeping the ball in play instead of hitting hard, and let balls that are going long hit the back glass before you play them.</p>
<p>Next: <a href="/guides/how-to-choose-a-padel-racket/">how to choose your first racket</a>.</p>
"""},
    {
        "slug": "how-to-choose-a-padel-racket", "title": "How to choose a padel racket",
        "desc": "Racket shapes, weights and materials explained, with what to look for as a beginner.",
        "body": """
<p>Padel rackets differ mainly in shape, weight and how hard the face is. For a first racket, shape matters most.</p>
<h2>Shape</h2>
<ul>
<li><strong>Round:</strong> the sweet spot is large and sits in the middle of the face. The balance is low, towards the handle, so the racket is easy to control. This is the best choice for beginners.</li>
<li><strong>Teardrop:</strong> a mix of control and power, with the balance in the middle. It suits improving players.</li>
<li><strong>Diamond:</strong> the weight sits towards the top, which adds power on smashes but makes the racket less forgiving. It is aimed at advanced players.</li>
</ul>
<h2>Weight</h2>
<p>Most adult rackets weigh between about 340 g and 380 g. A lighter racket is easier to manoeuvre and kinder to the elbow and shoulder. A heavier racket gives more power but is more tiring. If you are unsure, start towards the lighter end.</p>
<h2>Core and face</h2>
<p>The core is foam or rubber. A softer core gives more bounce off the face and is more comfortable, while a harder core rewards players who generate their own power. Faces are fibreglass, which is softer and cheaper, or carbon fibre, which is stiffer and more durable.</p>
<h2>A sensible first purchase</h2>
<ul>
<li>Hire for your first few sessions to find out what you like.</li>
<li>Choose a round, lighter racket with a soft core.</li>
<li>Spend modestly. An entry-level racket is fine while you learn.</li>
<li>Add an overgrip, and replace it when it gets slippery.</li>
</ul>
<p>New to the sport? Start with <a href="/guides/what-is-padel/">what padel is</a>.</p>
"""},
    {
        "slug": "how-to-book-a-padel-court", "title": "How to book a padel court in the UK",
        "desc": "How padel court booking works in the UK: apps, peak times, memberships and finding other players.",
        "body": """
<p>Booking padel is simple once you know how clubs are set up. Most courts in the UK fall into one of three types.</p>
<h2>Types of venue</h2>
<ul>
<li><strong>Pay and play clubs:</strong> anyone can book. You pay per court, usually for 60 or 90 minutes, and split the cost between four.</li>
<li><strong>Pay and play with membership:</strong> the same, with an optional membership that gives cheaper courts and a longer advance-booking window.</li>
<li><strong>Members' clubs:</strong> health clubs and some tennis clubs keep their courts for members and their guests.</li>
</ul>
<h2>Where to book</h2>
<p>Many UK padel clubs take bookings through the Playtomic app. Others use Matchi, the LTA's booking system or their own website. Each venue on our <a href="/padel-courts/">court pages</a> has a link to its booking or information page.</p>
<h2>Getting a good slot</h2>
<ul>
<li>Weekday evenings and weekend mornings go first. Book as early as the club allows.</li>
<li>Off-peak times, usually weekday daytimes, are cheaper and easier to get.</li>
<li>Outdoor courts can be affected by rain. Covered and indoor courts play in all weather.</li>
<li>Check the cancellation policy. Many clubs need 24 hours' notice.</li>
</ul>
<h2>If you do not have four players</h2>
<p>Booking apps let you open a match for others to join at your level. Clubs also run socials, often called Americano or Mexicano sessions, where you book one place and rotate partners. They are the quickest way to meet people to play with.</p>
<p>Prices and opening times change, so always confirm them with the venue before you travel.</p>
"""},
]

# Blog posts, newest first. date is ISO. Every factual claim needs a source link in the body.
POSTS = [
    {
        "slug": "indoor-padel-west-midlands", "date": "2026-12-31",
        "title": "Indoor padel in the West Midlands: where to play under a roof",
        "desc": "The indoor and covered padel courts in Birmingham, Solihull, Coventry, Wolverhampton, Dudley and Tipton, plus the indoor clubs just over the county boundary.",
        "body": """
<p>Most of the West Midlands' early padel courts were outdoors, at tennis and sports clubs. The newer venues are mainly in converted industrial units, which makes winter much easier. This round-up goes through the indoor and covered courts on our pages, town by town.</p>
<p>A quick note on the words. Indoor courts are inside a building. Covered or roofed courts have a roof but open sides, so they keep the rain off without keeping the cold out.</p>
<h2>Birmingham</h2>
<ul>
<li><strong>Core Padel:</strong> 6 indoor courts at Tyseley, B11, one of them a singles court. It is the largest indoor club in the city on our pages.</li>
<li><strong>Neighbourhood Padel:</strong> 4 courts under the railway arches in Digbeth, B5, with a cafe bar.</li>
<li><strong>David Lloyd Birmingham:</strong> 2 indoor courts at a members' club.</li>
<li><strong>Connect Padel Birmingham:</strong> 4 covered courts at Birmingham Moseley Rugby Club, B13.</li>
<li><strong>Powerleague Birmingham:</strong> 3 covered courts in Aston, B6.</li>
</ul>
<p>Addresses and booking links are on our <a href="/padel-courts/birmingham/">Birmingham page</a>.</p>
<h2>Dudley and Tipton</h2>
<p>The Black Country is new to our pages this week, and both of its venues are indoors.</p>
<ul>
<li><strong>Sandwell Padel:</strong> 3 indoor courts at Tipton Sports Academy, DY4. <a href="https://www.thebusinessdesk.com/westmidlands/?p=2096693" rel="noopener">The Business Desk reported in April 2025</a> that these were the first padel courts in the Black Country, run by Sandwell Leisure Trust for the council.</li>
<li><strong>Padel 7:</strong> 4 indoor doubles courts in a unit off Hall Street in Dudley, DY2. Its <a href="https://playtomic.com/clubs/padel-7-club" rel="noopener">Playtomic page</a> lists opening hours of 6am to 1am.</li>
</ul>
<p>See our <a href="/padel-courts/dudley/">Dudley and Tipton page</a>.</p>
<h2>Wolverhampton, Solihull and Coventry</h2>
<ul>
<li><strong>Padel Warehouse 52:</strong> 3 indoor courts (2 doubles and 1 singles) on Spring Road, WV4. The other venues on our <a href="/padel-courts/wolverhampton/">Wolverhampton page</a> are outdoors.</li>
<li><strong>Pure Padel Solihull:</strong> 3 roofed courts and 1 open-air court at Moseley Cricket Club in Shirley, B90. See <a href="/padel-courts/solihull/">Solihull</a>.</li>
<li><strong>Padel Studios Coventry:</strong> 3 indoor courts on Paragon Way, CV7, on the north side of the city. See <a href="/padel-courts/coventry/">Coventry</a>.</li>
</ul>
<h2>Just over the boundary</h2>
<p>Several indoor clubs sit a short drive outside the county, and four of these towns are also new on the site this week.</p>
<ul>
<li><strong>Tamworth:</strong> Padel Warehouse 52 at Fazeley has 4 indoor courts. It is on our <a href="/padel-courts/lichfield/">Lichfield and Tamworth page</a>, with the outdoor floodlit courts in Beacon Park that <a href="https://www.lichfielddc.gov.uk/news/article/1225/lichfields-brand-new-padel-courts-open-in-beacon-park" rel="noopener">Lichfield District Council opened in July 2026</a>.</li>
<li><strong>Kidderminster and Stourport:</strong> Pukka Padel (4 indoor courts) and Roscoes Padel Club (3 indoor courts). See <a href="/padel-courts/kidderminster/">Kidderminster</a>.</li>
<li><strong>Stratford-upon-Avon:</strong> Padel + Play has 5 indoor doubles courts off Alcester Road. See <a href="/padel-courts/stratford-upon-avon/">Stratford-upon-Avon</a>.</li>
<li><strong>Nuneaton:</strong> Core Padel Nuneaton (8 indoor courts) and Padel Haus Studios (4). See <a href="/padel-courts/nuneaton/">Nuneaton</a>.</li>
<li><strong>Warwick and Worcester:</strong> Padel Squared in <a href="/padel-courts/warwick/">Warwick</a> has 3 indoor courts, and <a href="/padel-courts/worcester/">Worcester</a> has two indoor clubs with 4 courts each.</li>
<li><strong>Stone:</strong> the town's first padel club, with two covered courts at Little Stoke Cricket Club, was due to open officially on 28 December 2026, according to <a href="https://alittlebitofstone.com/stones-first-padel-club-to-open-this-week-as-bookings-go-live/" rel="noopener">local news site A Little Bit of Stone</a>. It is on our new <a href="/padel-courts/stafford/">Stafford and Stone page</a>.</li>
</ul>
<h2>Tips for booking in winter</h2>
<ul>
<li>Weekday evenings fill first. Early mornings, lunchtimes and late slots are easier to get.</li>
<li>Covered courts can still be cold and damp at the edges, so bring layers and shoes with good grip.</li>
<li>If you cannot find three other players, look for social sessions or open matches on the booking app, where you book one place.</li>
</ul>
<p>Every listing in the county is on our <a href="/padel-courts/west-midlands/">West Midlands page</a>. New to booking? Read <a href="/guides/how-to-book-a-padel-court/">how to book a padel court</a>, and if it is your first game, <a href="/guides/first-padel-game-what-to-bring/">what to bring</a>.</p>
"""},
    {
        "slug": "singles-padel-two-players", "date": "2026-12-28",
        "title": "Can you play padel with two players? Singles padel explained",
        "desc": "Yes, two people can play padel. How singles works, what a singles court is, how to play one against one on a doubles court, and where to find singles courts.",
        "body": """
<p>Padel is built around doubles, but two people can play. This post explains how singles padel works and where to find a court for it.</p>
<h2>Is singles padel allowed?</h2>
<p>Yes. The <a href="https://www.ltapadel.org.uk/play/padel-faqs" rel="noopener">LTA Padel FAQs</a> say two people can play singles either on a standard doubles court or on a purpose-built singles court, and that the main rules stay the same: you serve underarm, the ball may bounce once, and you can use the walls.</p>
<p>It is a casual and training format rather than the official game, though. The <a href="https://www.padelfip.com/wp-content/uploads/2025/12/FIP_Rules-of-Padel.pdf" rel="noopener">International Padel Federation's rules</a> are written for pairs throughout and describe one court, 10 metres wide and 20 metres long. They do not set out a singles version.</p>
<h2>What is a singles court?</h2>
<p>A singles court is the same length as a normal court but narrower. A <a href="https://www.padelbrowser.com/blog/padel-singles-rules-how-to-play" rel="noopener">guide to singles padel from Padel Browser</a> puts it at about 6 metres wide instead of 10. The walls are the same, so there is simply less width for one player to cover.</p>
<p>Clubs mostly build them to fill an awkward space in a building, which is why many clubs have one or two and most have none.</p>
<h2>Playing one against one on a doubles court</h2>
<p>If your club has no singles court, you can still book a normal one. <a href="https://thepadelschool.com/post/learn-play-padel-with-two-players" rel="noopener">The Padel School's guide to two-player padel</a> describes two ways to do it:</p>
<ul>
<li><strong>Full width:</strong> use the whole court. This is very hard work, and the guide suggests it mainly for training.</li>
<li><strong>Narrowed court:</strong> agree that only part of the width is in play. The guide recommends this for a proper game.</li>
</ul>
<p>Either way, agree the boundaries, where serves must land and how long you will play before you start. Check the club's booking page too, because some clubs sell a doubles court as a four-player booking.</p>
<h2>How singles feels different</h2>
<ul>
<li>You cover every ball yourself, so it is more tiring than doubles. Shorter sets are a sensible choice.</li>
<li>Getting back to the middle after each shot matters more than hitting hard.</li>
<li>Deep shots and lobs buy you time. Risky winners cost more, because nobody is there to cover a miss.</li>
</ul>
<p>Scoring is the same as in doubles. Our <a href="/guides/padel-rules/">rules and scoring guide</a> covers it, and our post on <a href="/blog/padel-serve-rules/">serve rules</a> explains the serve.</p>
<h2>Where to find singles courts</h2>
<p>More than 30 venues on our pages have at least one singles court. These are some of the larger ones, by area.</p>
<ul>
<li><strong>South Yorkshire and north Derbyshire:</strong> Padel Master Doncaster (2), Play Padel Sheffield (1) and Padel 18 in Dronfield (1). See <a href="/padel-courts/doncaster/">Doncaster</a>, <a href="/padel-courts/sheffield/">Sheffield</a> and <a href="/padel-courts/dronfield/">Dronfield</a>.</li>
<li><strong>West and East Yorkshire:</strong> Strike Padel in <a href="/padel-courts/bradford/">Bradford</a> (2) and Court De Padel in <a href="/padel-courts/hull/">Hull</a> (2).</li>
<li><strong>Greater Manchester:</strong> Carbon Padel Club Manchester (5), Velocity Padel Wigan (3), Carbon Padel Club Rochdale (2) and Volt Padel Club in Bolton (2). All are on the <a href="/padel-courts/greater-manchester/">Greater Manchester page</a>.</li>
<li><strong>Lancashire:</strong> Burnley Padel Club, Pendle Padel Club, ClubHouse Blackburn and Ace Padel Lytham St Annes have one each. See the <a href="/padel-courts/lancashire/">Lancashire page</a>.</li>
<li><strong>Teesside:</strong> Padel Up Teesside in Stockton (2), on our <a href="/padel-courts/middlesbrough/">Middlesbrough page</a>.</li>
<li><strong>The Midlands:</strong> Padel Power in <a href="/padel-courts/northampton/">Northampton</a> (2), Core Padel in <a href="/padel-courts/birmingham/">Birmingham</a> (1), Core Padel <a href="/padel-courts/nuneaton/">Nuneaton</a> (1) and Padel Up <a href="/padel-courts/mansfield/">Mansfield</a>, where the booking page lists 2.</li>
<li><strong>Peterborough:</strong> Padel Tree (2, outdoor), on our new <a href="/padel-courts/peterborough/">Peterborough page</a>.</li>
</ul>
<p>On Playtomic, singles courts are labelled as single in the court list, so look for that label when you book.</p>
<p>Also new on the site this week are <a href="/padel-courts/altrincham/">Altrincham</a>, <a href="/padel-courts/wilmslow/">Wilmslow</a> and <a href="/padel-courts/warwick/">Warwick</a>. New to booking? Read <a href="/guides/how-to-book-a-padel-court/">how to book a padel court</a>.</p>
"""},
    {
        "slug": "indoor-padel-north-east", "date": "2026-12-24",
        "title": "Indoor padel in the North East: where to play under a roof",
        "desc": "The indoor and covered padel courts in Newcastle, Gateshead, Sunderland, Durham, Darlington, Hartlepool and Teesside, with court numbers and tips for booking in winter.",
        "body": """
<p>Winter on the North East coast is not kind to outdoor sport, so it helps that most of the region's padel courts are inside. This round-up goes through the indoor and covered venues on our pages from the Tyne down to the Tees, plus one large club in Sunderland that we do not list yet.</p>
<p>A quick note on the words. Indoor courts are inside a building. Covered or roofed courts have a roof but open sides, so they keep the rain off without keeping the cold out.</p>
<h2>Tyneside</h2>
<ul>
<li><strong>Project Padel Newcastle:</strong> 3 indoor courts at Benton, NE12, with a cafe and changing rooms.</li>
<li><strong>Powerleague Gateshead:</strong> 5 covered courts, booked through Playtomic.</li>
</ul>
<p>Both are on our <a href="/padel-courts/newcastle/">Newcastle page</a>, along with Padel Court Club at Quorum Business Park, which has since opened with canopy-covered courts, and the indoor Padel Up Tyneside in Gateshead.</p>
<h2>Sunderland</h2>
<p>We do not have a Sunderland page yet, because we only add a town once we have confirmed two venues. The one club we know of is a big one: the <a href="https://playtomic.com/clubs/true-padel-sunderland" rel="noopener">Playtomic page for True Padel Sunderland</a> lists 11 indoor courts, 7 doubles and 4 singles, at Thomsen Retail Park on Wessington Way, SR5. The same operator runs the largest club in Durham.</p>
<h2>Durham</h2>
<ul>
<li><strong>True Padel Durham:</strong> 9 indoor doubles courts at Belmont Industrial Estate, DH1, close to the A1(M).</li>
<li><strong>DHM Padel:</strong> 2 indoor doubles courts at Thinford Park, DH6, near Spennymoor.</li>
</ul>
<p>Addresses and booking links are on our <a href="/padel-courts/durham/">Durham page</a>.</p>
<h2>Darlington</h2>
<ul>
<li><strong>Pure Padel Darlington:</strong> 7 indoor doubles courts on Blackett Road, DL1.</li>
</ul>
<p>The town's other venue, Atmos Padel at Darlington RFC, has 4 outdoor floodlit courts. See our <a href="/padel-courts/darlington/">Darlington page</a>.</p>
<h2>Hartlepool</h2>
<p>Hartlepool is new to our pages this week, with two clubs in industrial units on the south side of the town.</p>
<ul>
<li><strong>Padel at the Toolroom:</strong> indoor singles and doubles courts, plus a junior court, off Tofts Road East, TS25. Its <a href="https://playtomic.com/clubs/padel-at-the-toolroom" rel="noopener">Playtomic page</a> lists opening hours of 6.30am to 10.30pm every day.</li>
<li><strong>Vida Del Padel Hartlepool:</strong> 3 courts, one of them a singles court, at Park View Industrial Estate, TS25. Its <a href="https://playtomic.com/clubs/vida-del-padel-hartlepool" rel="noopener">Playtomic page</a> lists hours of 6am to 11pm.</li>
</ul>
<p>Opening hours change, so check the booking page before you plan an early or late game. Details are on our <a href="/padel-courts/hartlepool/">Hartlepool page</a>.</p>
<h2>Stockton and Middlesbrough</h2>
<ul>
<li><strong>Padel Up Teesside:</strong> 8 indoor courts (6 doubles and 2 singles) at Preston Farm, Stockton-on-Tees, TS18. It is the largest club on Teesside on our pages.</li>
<li><strong>Tennis World Middlesbrough:</strong> 3 doubles courts off Marton Road, TS4. One is indoor and two are roofed. It is open to non-members.</li>
</ul>
<p>Both are on our <a href="/padel-courts/middlesbrough/">Middlesbrough page</a>.</p>
<h2>Tips for booking in winter</h2>
<ul>
<li>Indoor courts on weekday evenings go first. Book as far ahead as the club allows, or try early mornings and weekday lunchtimes.</li>
<li>The bigger clubs, in Sunderland, Durham, Stockton and Darlington, are the best bet at short notice.</li>
<li>Singles courts help when you cannot find four players. Padel Up Teesside and both Hartlepool clubs have them.</li>
<li>Covered courts are open at the sides, so dress for the temperature outside.</li>
<li>If you only need one place, look for a social session. Our post on <a href="/blog/padel-americano-mexicano-explained/">Americano and Mexicano nights</a> explains how they work.</li>
</ul>
<p>All of our listings for the area are on the <a href="/padel-courts/county-durham/">County Durham</a> and <a href="/padel-courts/teesside/">Teesside</a> pages. Also new this week are <a href="/padel-courts/wirral/">the Wirral</a>, <a href="/padel-courts/bury/">Bury</a>, <a href="/padel-courts/shrewsbury/">Shrewsbury</a> and <a href="/padel-courts/worcester/">Worcester</a>. Heading south or west? See our round-ups of indoor padel in <a href="/blog/indoor-padel-west-yorkshire/">West Yorkshire</a> and <a href="/blog/indoor-padel-greater-manchester/">Greater Manchester</a>. New to booking? Read <a href="/guides/how-to-book-a-padel-court/">how to book a padel court</a>.</p>
"""},
    {
        "slug": "indoor-padel-greater-manchester", "date": "2026-12-21",
        "title": "Indoor padel in Greater Manchester: where to play under a roof",
        "desc": "The indoor and covered padel courts in Manchester, Trafford, Bolton, Wigan, Rochdale, Oldham and Stockport, sorted by how much shelter you get.",
        "body": """
<p>Greater Manchester has more padel courts under a roof than any other county we cover. Across the five boroughs on our pages there are nine fully indoor clubs with 60 indoor courts between them, plus five venues with covered courts. This round-up sorts them by area, so you can find the nearest dry game.</p>
<p>A quick note on the words. Indoor courts are inside a building. Covered courts have a roof but open sides, so they keep the rain off without keeping the cold out.</p>
<h2>Manchester and Trafford</h2>
<ul>
<li><strong>Trafford City Padel:</strong> 11 indoor courts on Trafford Way, M41. It is the largest indoor venue on our <a href="/padel-courts/manchester/">Manchester page</a>.</li>
<li><strong>Pure Padel Manchester:</strong> 6 indoor courts on Dutton Street, Cheetham Hill, a short walk north of the city centre.</li>
</ul>
<p>If those are full, three venues have covered courts: Powerleague Manchester Nicholls in Ardwick (6 covered courts), Soul Padel Stockport on George's Road (6) and Manchester Padel Club at Heald Green (4 covered courts and 3 outdoor).</p>
<h2>Bolton</h2>
<ul>
<li><strong>Just Padel Bolton:</strong> 8 indoor courts (7 doubles and 1 singles) at Bolton Central Business Park, BL3.</li>
<li><strong>Volt Padel Club:</strong> 6 indoor courts (4 doubles and 2 singles) on Hulme Street, BL1.</li>
</ul>
<p>Powerleague Bolton in Leverhulme Park adds 4 covered doubles courts. All three are on our <a href="/padel-courts/bolton/">Bolton page</a>.</p>
<h2>Wigan</h2>
<ul>
<li><strong>Velocity Padel Wigan:</strong> 12 indoor courts (9 doubles and 3 singles) on the Wheatlea Industrial Estate, WN3. It is the biggest indoor club in the county on our pages.</li>
</ul>
<p>Wigan Sports Club on Parsons Walk has 3 doubles courts that the club describes as covered, and Padel Parx at the Cotton Works has 3 courts. See our <a href="/padel-courts/wigan/">Wigan page</a> for details, including the covered courts the council has announced for Robin Park, which we have not confirmed as open.</p>
<h2>Rochdale</h2>
<ul>
<li><strong>Carbon Padel Club Rochdale:</strong> 10 indoor courts (8 doubles and 2 singles) at Belfield, OL16.</li>
<li><strong>The Padel Spot:</strong> 3 indoor doubles courts, plus an outdoor singles court, at Caldershaw Business Park, OL12.</li>
</ul>
<p>Both are on our <a href="/padel-courts/rochdale/">Rochdale page</a>.</p>
<h2>Oldham</h2>
<p>Oldham is new to our pages this week. Its two venues are small, but both are indoors and both open late.</p>
<ul>
<li><strong>Park Padel Sports Club:</strong> 3 indoor courts (2 doubles and 1 singles) on Park Road, OL8. Its <a href="https://playtomic.com/clubs/park-padel-sports-club" rel="noopener">Playtomic page</a> lists opening hours of 9am to midnight every day.</li>
<li><strong>Padel Inn Oldham:</strong> 1 indoor doubles court at Belgrave Mill on Honeywell Lane, OL8. Its <a href="https://playtomic.com/clubs/padel-inn-oldham" rel="noopener">Playtomic page</a> lists hours of 6am to 2am, the latest closing time of any venue we list in the county.</li>
</ul>
<p>Opening hours change, so check the booking page before you plan a late game. Addresses are on our <a href="/padel-courts/oldham/">Oldham page</a>.</p>
<h2>Outdoor courts for a dry day</h2>
<p>Outdoor courts are usually easier to book in winter. In Manchester we list Club de Padel on Owen Street (4 courts), The Northern in West Didsbury (2 courts) and David Lloyd Manchester Trafford City (3 courts, for David Lloyd members). Glass and artificial grass are slippery when wet, so take it steady in the first few games.</p>
<h2>Tips for booking in winter</h2>
<ul>
<li>Indoor courts on weekday evenings go first. Book as far ahead as the club allows.</li>
<li>The clubs with ten or more courts, at Trafford, Wigan and Rochdale, are the best bet at short notice.</li>
<li>Singles courts help when you cannot find four players. Just Padel Bolton, Volt, Velocity, Carbon and Park Padel all have at least one.</li>
<li>If you only need one place, look for a social session. Our post on <a href="/blog/padel-americano-mexicano-explained/">Americano and Mexicano nights</a> explains how they work.</li>
</ul>
<p>Every listing in the county is on our <a href="/padel-courts/greater-manchester/">Greater Manchester page</a>. Also new this week are <a href="/padel-courts/st-helens/">St Helens</a>, <a href="/padel-courts/macclesfield/">Macclesfield</a>, <a href="/padel-courts/nantwich/">Nantwich and Crewe</a> and <a href="/padel-courts/durham/">Durham</a>. For neighbouring counties, see our round-ups of <a href="/blog/indoor-padel-lancashire/">indoor padel in Lancashire</a> and <a href="/blog/indoor-padel-west-yorkshire/">West Yorkshire</a>. New to booking? Read <a href="/guides/how-to-book-a-padel-court/">how to book a padel court</a>.</p>
"""},
    {
        "slug": "indoor-padel-lancashire", "date": "2026-12-17",
        "title": "Indoor padel in Lancashire: where to play this winter",
        "desc": "The indoor padel clubs in Preston, Blackburn, Burnley, Pendle and the Fylde coast, with court numbers, late opening hours and tips for booking in winter.",
        "body": """
<p>Lancashire is well served for a county where it rains this much. Across the four areas we cover there are eight indoor clubs with 48 indoor courts between them. This round-up goes through the venues on our pages from east to west, and ends with the outdoor courts for a dry day.</p>
<h2>Burnley and Pendle</h2>
<p>East Lancashire has two of the biggest clubs in the county.</p>
<ul>
<li><strong>Burnley Padel Club:</strong> 10 indoor courts (9 doubles and 1 singles) on Widow Hill Road, BB10. Its <a href="https://playtomic.com/clubs/burnley-padel-club" rel="noopener">Playtomic page</a> lists opening hours of 6am to 11pm every day.</li>
<li><strong>Pendle Padel Club:</strong> 6 indoor courts (5 doubles and 1 singles) on Lindred Road in Brierfield, BB9. Its <a href="https://playtomic.com/en/clubs/pendle-padel-club" rel="noopener">Playtomic page</a> lists hours of 6am to midnight.</li>
</ul>
<p>Pendle came first, opening in August 2025 according to <a href="https://www.lancashirebusinessview.co.uk/latest-news-and-features/plans-submitted-for-burnleys-first-indoor-padel-club-at-former-boohoo-site-408" rel="noopener">Lancashire Business View</a>, which also reported in April 2026 that its owners had applied to open an indoor club in Burnley. Burnley Council has separately proposed three covered courts in Towneley Park, <a href="https://www.central.radio/news/east-lancashire-news/padel-courts-planned-for-burnley-park/" rel="noopener">Central Radio reported</a> in March 2026. Those are not confirmed as open, so we list them as planned on our <a href="/padel-courts/burnley/">Burnley page</a>.</p>
<h2>Blackburn</h2>
<p>Both Blackburn clubs are indoors, and both are on the eastern side of the town.</p>
<ul>
<li><strong>Slazenger Padel Clubs Blackburn:</strong> 9 indoor doubles courts on Haslingden Road, BB1.</li>
<li><strong>ClubHouse Blackburn:</strong> 6 indoor courts (5 doubles and 1 singles) at the Peel Centre, Whitebirk.</li>
</ul>
<p>Details and booking links are on our <a href="/padel-courts/blackburn/">Blackburn page</a>.</p>
<h2>Preston</h2>
<p>Preston's indoor courts are split between Fulwood and the city centre.</p>
<ul>
<li><strong>Performance Padel:</strong> 4 indoor courts on Caxton Road, Fulwood.</li>
<li><strong>Just Padel Preston:</strong> 2 indoor courts on Corporation Street in the city centre.</li>
</ul>
<p>Fr Padel on Parker Street also takes bookings through Playtomic. We have not confirmed its court details, so check its booking page. All of them are on our <a href="/padel-courts/preston/">Preston page</a>.</p>
<h2>Blackpool and Lytham St Annes</h2>
<ul>
<li><strong>Just Padel Blackpool:</strong> 6 indoor doubles courts at Squires Gate Business Park, FY4.</li>
<li><strong>Ace Padel Lytham St Annes:</strong> 5 indoor courts (4 doubles and 1 singles) on the Queensway Industrial Estate, FY8.</li>
</ul>
<p>See our <a href="/padel-courts/blackpool/">Blackpool page</a> for both.</p>
<h2>Outdoor courts for a dry day</h2>
<p>Outdoor courts are usually easier to book in winter. We list three in the county: Atmos Padel at Lowther Gardens in Lytham (4 floodlit courts), Game4Padel at West View Leisure Centre in Preston (2 courts) and Broughton Padel, north of Preston, which has floodlit courts. Glass and artificial grass are slippery when wet, so take it steady in the first few games.</p>
<h2>Tips for booking in winter</h2>
<ul>
<li>Indoor courts on weekday evenings go first. Book as far ahead as the club allows.</li>
<li>If you can play before work or late at night, the long hours at Burnley and Pendle help. Opening hours change, so check the booking page first.</li>
<li>Singles courts are worth a look when you cannot find four players. Burnley, Pendle, ClubHouse Blackburn and Ace Padel Lytham St Annes each have one.</li>
<li>Indoor halls can still be cold in December. Bring a layer for the warm-up, and read <a href="/guides/first-padel-game-what-to-bring/">what to wear and bring</a> if it is your first game.</li>
</ul>
<p>Every listing in the county is on our <a href="/padel-courts/lancashire/">Lancashire page</a>. Just over the county boundary, we have also added <a href="/padel-courts/rochdale/">Rochdale</a> this week, along with <a href="/padel-courts/darlington/">Darlington</a>, <a href="/padel-courts/burton-upon-trent/">Burton upon Trent</a> and <a href="/padel-courts/solihull/">Solihull</a>. For Yorkshire, see our round-ups of <a href="/blog/indoor-padel-west-yorkshire/">indoor padel in West Yorkshire</a> and <a href="/blog/indoor-padel-south-yorkshire-winter/">South Yorkshire</a>. New to booking? Read <a href="/guides/how-to-book-a-padel-court/">how to book a padel court</a>.</p>
"""},
    {
        "slug": "padel-golden-point-star-point", "date": "2026-12-14",
        "title": "Golden point and star point in padel: what happens at deuce",
        "desc": "What to do at 40-40 in padel: advantage, golden point and the new star point explained, who chooses the receiving side and which to use in a club game.",
        "body": """
<p>Padel is scored like tennis until a game reaches 40-40. From there, there are now three ways to finish it, and the pair across the net may not have the same one in mind as you. The <a href="https://www.padelfip.com/wp-content/uploads/2025/12/FIP_Rules-of-Padel.pdf" rel="noopener">International Padel Federation's Rules of Padel</a> list all three as options under rule 1. This is how each one works, and how to choose between them.</p>
<h2>Advantage</h2>
<p>This is the method tennis players already know, and the one the <a href="https://www.ltapadel.org.uk/play/how-to-get-started-playing-padel/rules" rel="noopener">LTA's summary of the rules</a> describes. At three points each the score is deuce. The pair that wins the next point has the advantage. If they win the point after that, they win the game. If they lose it, the score goes back to deuce, and this repeats for as long as it takes.</p>
<h2>Golden point</h2>
<p>The FIP rules call this "no advantage" scoring. At deuce you play one deciding point, the golden point, and whoever wins it wins the game.</p>
<p>The receiving pair chooses whether the serve comes to the right or the left side of the court. They cannot swap positions for the point, so in practice they are choosing which of them returns.</p>
<h2>Star point</h2>
<p>Star point is the newest of the three. The federation's general assembly approved it on 28 November 2025 and it came in on the professional circuits in 2026, starting in January and reaching Premier Padel at the Riyadh P1 in February, according to the <a href="https://www.padelfip.com/2025/12/between-innovation-and-tradition-introducing-the-star-point-the-scoring-system-that-appeals-to-everyone/" rel="noopener">FIP's announcement</a>. It sits halfway between the other two:</p>
<ul>
<li><strong>First deuce:</strong> play an advantage as normal. If the pair with the advantage lose the next point, it is deuce again.</li>
<li><strong>Second deuce:</strong> play a second advantage in the same way.</li>
<li><strong>Third deuce:</strong> one deciding point, the star point. As with a golden point, the receiving pair chooses the side and cannot change positions.</li>
</ul>
<p>The federation's stated aim is to put a limit on how long a game can last without dropping advantage play altogether. Count it through and a game can run for no more than five points after the first deuce.</p>
<h2>Which one to use</h2>
<ul>
<li><strong>A friendly game:</strong> agree it before the first serve. All three are in the rules, so none of them is wrong. Golden point keeps games short, which helps when the court is booked for a fixed slot.</li>
<li><strong>Leagues and tournaments:</strong> the organiser decides, so read the entry details. Shortened formats are common. The <a href="https://www.lta.org.uk/support-centre/competing/competing-in-padel/what-are-the-draw-and-scoring-formats-for-lta-sanctioned-padel-tournaments" rel="noopener">LTA's guide to tournament formats</a>, for example, lists short sets to four games as the minimum at its regional and county grades and a single set at local grade.</li>
<li><strong>Americano and Mexicano nights:</strong> the question never comes up, because every rally is worth one point. Our post on <a href="/blog/padel-americano-mexicano-explained/">how those formats work</a> explains the scoring.</li>
</ul>
<h2>Playing the deciding point</h2>
<ul>
<li>If you are receiving, decide quickly and without fuss who takes the return. Most pairs give it to the steadier returner.</li>
<li>If you are serving, get the first serve in. Our guide to the <a href="/blog/padel-serve-rules/">serve rules</a> covers the faults to avoid.</li>
<li>Say the score and the method out loud before the point, so nobody is surprised when the game ends.</li>
</ul>
<h2>Try it on court</h2>
<p>For everything else, read the <a href="/guides/padel-rules/">rules and scoring guide</a>, and our post on <a href="/blog/padel-levels-explained/">padel levels</a> if you are joining an open match. Then <a href="/padel-courts/">find a court near you</a>. This week we added pages for <a href="/padel-courts/wigan/">Wigan</a>, <a href="/padel-courts/blackburn/">Blackburn</a>, <a href="/padel-courts/blackpool/">Blackpool</a>, <a href="/padel-courts/telford/">Telford</a> and <a href="/padel-courts/northampton/">Northampton</a>, and there is now a county page for <a href="/padel-courts/lancashire/">Lancashire</a>.</p>
"""},
    {
        "slug": "padel-serve-rules", "date": "2026-12-10",
        "title": "Padel serve rules: how to serve legally and the faults to avoid",
        "desc": "The padel serve rules in plain English: where to stand, the bounce, waist height, the fence and glass rule, lets, and tips for a serve that works.",
        "body": """
<p>The serve is the first thing new padel players get wrong, usually because they bring habits from tennis. It is underarm, it has to bounce first, and the walls and fence change what counts as in. This guide goes through the serve rules one at a time, using the <a href="https://www.padelfip.com/wp-content/uploads/2025/12/FIP_Rules-of-Padel.pdf" rel="noopener">International Padel Federation's Rules of Padel</a> (the edition applied from 1 January 2026) and the <a href="https://www.ltapadel.org.uk/play/how-to-get-started-playing-padel/rules/" rel="noopener">LTA's summary of the rules</a>.</p>
<h2>Where to stand</h2>
<p>Stand behind the service line, between the centre line and the side wall. Under rule 6 of the FIP rules your feet must not touch the service line or cross the imaginary extension of the centre line, and at least one foot must be on the ground when you hit the ball.</p>
<p>The first point of every game is served from the right-hand side, diagonally into the box on the receiver's left. After that you swap sides for each point, as in tennis.</p>
<h2>The bounce and the waist rule</h2>
<p>You do not throw the ball up. You drop it so it bounces on the ground behind the service line, on your own side of the centre line, and then hit it. The FIP rules say the ball must be at or below waist level when you strike it.</p>
<p>The rules count a serve from the moment you hit the ball or try to, so a swing and a miss is a fault.</p>
<h2>Where the serve has to land</h2>
<p>The ball must cross the net and bounce in the service box diagonally opposite. The lines count as in. What happens after that bounce is where padel differs from tennis:</p>
<ul>
<li><strong>It hits the glass:</strong> the serve is good and the receiver has to play it, as the LTA's summary confirms.</li>
<li><strong>It hits the metal fence before bouncing a second time:</strong> fault. This is rule 7.1 in the FIP rules, and it is the one beginners most often miss.</li>
<li><strong>It bounces outside the box, or hits the net and drops short:</strong> fault.</li>
<li><strong>It hits your own partner:</strong> fault.</li>
</ul>
<p>You get two serves. Miss both and the other pair win the point.</p>
<h2>Lets</h2>
<p>If the serve touches the net and still lands in the correct box, it is a let and you take that serve again, provided it does not then hit the fence before its second bounce. A let on a first serve gives you two serves again. A let on a second serve gives you one.</p>
<p>The serve is also replayed if the receiver was not ready.</p>
<h2>Returning serve</h2>
<p>The receiver must let the serve bounce. You cannot volley a return. If the serve hits the receiver or their racket before it bounces, the server wins the point (FIP rule 8).</p>
<h2>Who serves when</h2>
<p>One player serves for a whole game. The serve then passes to the other pair, and partners take turns, so each player serves one game in four. Each pair chooses its order at the start of a set and keeps it until the set ends.</p>
<h2>Tips for a serve that works</h2>
<p>The <a href="https://ltapadel.org.uk/play/padel-tips-and-techniques/serve/" rel="noopener">LTA's coaching advice on the serve</a> is a useful corrective for anyone trying to hit aces:</p>
<ul>
<li>Aim deep in the box. A serve that lands near the back is harder to return than a fast one that lands short.</li>
<li>Use the side glass. A serve that bounces and then runs into the side glass is awkward at every level.</li>
<li>Vary the speed and direction so the receiver cannot settle.</li>
<li>Follow your serve to the net. The coaches treat the serve as a way to get forward, because pairs at the net win more points.</li>
</ul>
<p>A slower serve that goes in is worth more than a hard one that clips the fence.</p>
<h2>Try it on court</h2>
<p>For the rest of the game, read our <a href="/guides/padel-rules/">rules and scoring guide</a> and <a href="/guides/padel-vs-tennis/">how padel differs from tennis</a>. Then <a href="/padel-courts/">find a court near you</a>: this week we added pages for <a href="/padel-courts/bolton/">Bolton</a>, <a href="/padel-courts/chester/">Chester</a>, <a href="/padel-courts/wolverhampton/">Wolverhampton</a>, <a href="/padel-courts/leicester/">Leicester</a> and <a href="/padel-courts/middlesbrough/">Middlesbrough</a>. If you are booking for the first time, <a href="/guides/how-to-book-a-padel-court/">this guide explains how</a>, and our post on <a href="/blog/padel-levels-explained/">padel levels</a> will help you pick the right session.</p>
"""},
    {
        "slug": "padel-levels-explained", "date": "2026-12-07",
        "title": "Padel levels explained: what the numbers mean and how to find yours",
        "desc": "How padel levels work on Playtomic, Matchi and the LTA scale, what a beginner should pick and how your level changes as you play.",
        "body": """
<p>Book a social session or join an open match at almost any padel club and you will be asked for a level. It is only a number that helps the club put you on court with people of a similar standard, but there is more than one scale in use, and that is where most of the confusion comes from. Here is how the three you are most likely to meet in the UK work.</p>
<h2>Playtomic: 0 to 7</h2>
<p>Most of the venues on our pages take bookings through Playtomic, so this is the number you will see most often. <a href="https://playtomic.com/blog/padel-levels" rel="noopener">Playtomic's own guide</a> describes a scale from 0 to 7, with 7 the highest, that moves up and down with your match results.</p>
<p>You get your first level by answering a short set of questions about your experience when you set up your profile. According to <a href="https://playerhelp.playtomic.com/hc/en-gb/articles/43310980754193-How-the-Playtomic-level-system-works" rel="noopener">Playtomic's player help centre</a>, you can only take that assessment once, so answer it honestly.</p>
<p>After that, the same help page explains, your level changes only when you play competitive matches. Matches marked as casual do not count. How far it moves depends on the result, the levels of your partner and your opponents, and something Playtomic calls reliability.</p>
<h2>What reliability means</h2>
<p>Reliability is how confident the system is in your number. New players start with low reliability, so their level swings more after each match. As you log more competitive matches it settles down and the changes get smaller. This is also why you and your partner can see different changes after the same match. Playtomic says reliability is set automatically and cannot be adjusted by hand.</p>
<p>The score has to be a valid set for the match to count. Playtomic gives 6-4 and 7-6 as valid and 6-5 as not valid. A level also stays put if a player rejects the result.</p>
<h2>Matchi: 1 to 10</h2>
<p>Some clubs use Matchi instead, including two Game4Padel venues on our pages, in <a href="/padel-courts/preston/">Preston</a> and <a href="/padel-courts/warrington/">Warrington</a>. <a href="https://www.matchi.se/levels" rel="noopener">Matchi's scale</a> runs from 1 to 10 and gives each step a name. Level 1 is a newcomer who is still learning to make contact with the ball, levels 4 to 6 are the intermediate bands and 10 is a professional.</p>
<p>The two scales do not line up, so a 3 on one app is not a 3 on the other. Check which system a session is using before you sign up.</p>
<h2>The LTA's descriptions: 1.0 to 7.0</h2>
<p>If you are not sure how to judge yourself, the <a href="https://www.lta.org.uk/advantage-home/my-game/what-is-my-padel-rating/" rel="noopener">LTA's padel rating guide</a> is the most useful read, because it describes each step in plain words. A few examples from it:</p>
<ul>
<li><strong>1.0:</strong> you are still working on getting the ball in play.</li>
<li><strong>2.5:</strong> you can rally with basic shots but lack technique.</li>
<li><strong>3.0:</strong> you are fairly consistent and starting to use tactics such as playing off the wall.</li>
<li><strong>3.5:</strong> where competent tennis and squash players who are new to padel usually sit.</li>
<li><strong>5.0:</strong> an experienced tournament player.</li>
</ul>
<h2>What to pick if you are new</h2>
<ul>
<li>Be honest in the first questionnaire. A level that is too high puts you in matches you will not enjoy, and nor will your partner.</li>
<li>If you are between two answers, choose the lower one. A few competitive wins will move you up quickly while your reliability is low.</li>
<li>Look for sessions labelled beginner or introduction for your first few games. Clubs list these in their booking app or on their website.</li>
<li>Use casual matches when you just want a game, and competitive ones when you want your level to move.</li>
</ul>
<p>A level is a matchmaking tool, not a grade. It will be rough at first and become more accurate the more competitive matches you play.</p>
<p>To get started, <a href="/padel-courts/">find a court near you</a> and read <a href="/guides/how-to-book-a-padel-court/">how court booking works</a>. If you would like a sociable first event, our post on <a href="/blog/padel-americano-mexicano-explained/">Americano and Mexicano nights</a> explains the format, and the <a href="/guides/padel-rules/">rules and scoring guide</a> covers the basics.</p>
"""},
    {
        "slug": "indoor-padel-west-yorkshire", "date": "2026-12-03",
        "title": "Indoor padel in West Yorkshire: where to play under a roof",
        "desc": "The indoor, covered and outdoor padel courts in Leeds, Bradford, Wakefield and Huddersfield, sorted by how much shelter you get.",
        "body": """
<p>We list padel venues in four West Yorkshire towns and cities, but not all of them are much use on a wet December evening. This round-up sorts the venues on our pages by what is over your head, so you can pick one that suits the weather.</p>
<p>A quick note on the words. Indoor courts are inside a building. Covered courts have a roof but open sides, so they keep the rain off without keeping the cold out. Outdoor courts have neither, though most are floodlit.</p>
<h2>Leeds: the two big indoor centres</h2>
<p>Leeds has the most indoor courts in the county, in two large venues east of the city centre.</p>
<ul>
<li><strong>Slazenger Padel Club Leeds North:</strong> 12 indoor courts at Plateworks on Coal Road, LS14. It is the largest venue we list anywhere in Yorkshire.</li>
<li><strong>Optimum Padel:</strong> 8 indoor courts at Cross Green Vale, LS9.</li>
</ul>
<p>With 20 indoor courts between them, these two are the best bet for a peak-time booking at short notice.</p>
<h2>Bradford: two indoor clubs</h2>
<p>Both of the Bradford venues we list are indoors.</p>
<ul>
<li><strong>Strike Padel:</strong> 5 indoor panoramic courts at Beckside Business Park, BD7. Its <a href="https://playtomic.com/clubs/strike-padel" rel="noopener">Playtomic page</a> lists opening hours of 7am to midnight every day.</li>
<li><strong>Salus Padel at Bene Bradford:</strong> 4 indoor courts at Wardley House, BD5, in the city centre. Its <a href="https://playtomic.com/clubs/salus-padel" rel="noopener">Playtomic page</a> lists hours of 7am to 1am, which makes it one of the latest-closing venues on our pages.</li>
</ul>
<p>Opening hours change, so check the booking page before you plan a late game.</p>
<h2>Huddersfield: covered courts</h2>
<p>Game4Padel at Huddersfield Lawn Tennis and Squash Club has 2 covered, floodlit courts on Cemetery Road. They are open to non-members. You will stay dry, but bring a layer for the first few games.</p>
<h2>Wakefield: outdoor for now</h2>
<p>Wakefield's two open clubs are both outdoors: Wakefield Sports and Padel Club on Eastmoor Road and Castle Padel Club at Sandal Rugby Club, with 4 courts each.</p>
<p>That should change soon. Vida Del Padel has announced a club at Navigation Yard with four doubles courts and one singles court, which it describes as all under one roof. When we checked in early December 2026, the <a href="https://vidadelpadel.com/pages/wakefield" rel="noopener">club's own page</a> was still marked as opening soon, so we list it as not yet confirmed open. Check before you travel.</p>
<h2>Outdoor courts in Leeds</h2>
<p>If the forecast is dry, Leeds also has outdoor courts at Pukka Padel on Pontefract Lane (4 courts), at Rawdon Golf, Lawn Tennis and Padel Club (2 courts), at Pure Padel North Leeds at Moor Allerton Golf Club (4 courts) and at David Lloyd Leeds (3 courts, for David Lloyd members).</p>
<h2>Tips for booking in winter</h2>
<ul>
<li>Indoor courts on weekday evenings go first. Book as far ahead as the venue allows.</li>
<li>Weekday daytimes and early mornings are much easier to get.</li>
<li>If you only need one place, look for a social session. Our post on <a href="/blog/padel-americano-mexicano-explained/">Americano and Mexicano nights</a> explains how they work.</li>
</ul>
<p>Addresses, access details and booking links are on our <a href="/padel-courts/leeds/">Leeds</a>, <a href="/padel-courts/bradford/">Bradford</a>, <a href="/padel-courts/wakefield/">Wakefield</a> and <a href="/padel-courts/huddersfield/">Huddersfield</a> pages, or see every listing in <a href="/padel-courts/west-yorkshire/">West Yorkshire</a>. If you are further south, we have a matching round-up of <a href="/blog/indoor-padel-south-yorkshire-winter/">indoor padel in South Yorkshire</a>. New to booking? Read <a href="/guides/how-to-book-a-padel-court/">how to book a padel court</a>.</p>
"""},
    {
        "slug": "padel-americano-mexicano-explained", "date": "2026-11-30",
        "title": "Padel Americano and Mexicano explained: how they work and how to score",
        "desc": "What happens at a padel Americano or Mexicano night: how partners rotate, how the points are counted and what to expect at your first one.",
        "body": """
<p>Look at the events list for almost any padel club and you will see the word Americano. It is a social format, and an easy way to get a game if you do not have three friends who play. Here is how it works, so you know what you are signing up for.</p>
<h2>What an Americano is</h2>
<p>An Americano is a short tournament where you enter on your own. Each round you are given a different partner and different opponents, and the points you win are added up across the rounds, as <a href="https://helpmanager.playtomic.com/hc/en-gb/articles/44129657203985-New-Tournament-Tools-King-of-the-Court-Americano-and-Mexicano" rel="noopener">Playtomic's guide for club organisers</a> describes it. The idea is to play with and against as many people as possible.</p>
<h2>How the scoring works</h2>
<p>You do not play games and sets. Each round is played to a fixed number of points in total, usually 16, 24 or 32, and every rally is worth one point, according to the <a href="https://intercom.help/padelos/en/articles/11018524-americano" rel="noopener">PadelOS help centre</a>. In a 24-point round the result might be 14 to 10.</p>
<p>Both players in a pair take their pair's score into their own running total. In that example the winners add 14 each and the other two add 10 each. This is why no round is a write-off: every point you win counts towards your final total, even in a round you lose.</p>
<p>The serve passes between the pairs every few points. The organiser will tell you the exact pattern on the night.</p>
<p>At the end, the leaderboard is normally ranked by total points. Playtomic notes that organisers can choose to rank by rounds won instead, so check which is being used.</p>
<h2>How Mexicano is different</h2>
<p>In an Americano the pairings are mixed. In a Mexicano the draw for each round follows the current standings, so the games become more even as the session goes on. <a href="https://matchi.zendesk.com/hc/en-gb/articles/14932348148509-Padelboard-Q-A" rel="noopener">Matchi's tournament guide</a> describes both as individually scored, and also lists team versions of each, where you keep the same partner all the way through.</p>
<p>Playtomic's guide suggests Americano for social events where everyone mixes and Mexicano when the organiser wants closer matches. PadelOS also points to Mexicano as the alternative when the gap in levels across the group is large.</p>
<h2>How it differs from open play</h2>
<p>Some clubs also run open play sessions. These rotate players in a similar way, but there is no score, no leaderboard and no winner, as <a href="https://playtomic.com/blog/what-is-open-play-in-padel" rel="noopener">Playtomic explains</a>. If you want the mixing without the competition, look for those instead.</p>
<h2>What to expect at your first one</h2>
<ul>
<li><strong>Numbers:</strong> PadelOS gives the ideal as one court for every four players, so an eight-player Americano uses two courts.</li>
<li><strong>Time:</strong> allow about two hours. A 24-point round takes around ten minutes, by the same guide.</li>
<li><strong>Level:</strong> most clubs label each event with a level range. Pick a beginner one for your first go.</li>
<li><strong>Booking:</strong> you book a single place, not a court. Turn up ten minutes early, because the first round starts on time.</li>
<li><strong>Etiquette:</strong> call the score out loud after every point, and swap ends or courts promptly between rounds.</li>
</ul>
<h2>Where to find one</h2>
<p>Americanos are listed in each club's booking app or on its website, usually under events, activities or tournaments. Our <a href="/padel-courts/">court pages</a> link to the booking page for every venue we list, including clubs in <a href="/padel-courts/sheffield/">Sheffield</a>, <a href="/padel-courts/leeds/">Leeds</a>, <a href="/padel-courts/manchester/">Manchester</a> and <a href="/padel-courts/birmingham/">Birmingham</a>.</p>
<p>New to the sport? Read the <a href="/guides/padel-rules/">rules and scoring guide</a> first, then <a href="/guides/how-to-book-a-padel-court/">how booking works</a>.</p>
"""},
    {
        "slug": "indoor-padel-south-yorkshire-winter", "date": "2026-11-28",
        "title": "Where to play indoor padel in South Yorkshire this winter",
        "desc": "The indoor and covered padel courts in and around Sheffield, Doncaster and Barnsley, and what the difference means in winter.",
        "body": """
<p>Padel in January is a different game outdoors. The ball slows down, the glass gets wet and a cold evening session can feel long. If you want to keep playing through the winter, it helps to know which local courts have a roof.</p>
<h2>Indoor or covered?</h2>
<p>Venues use the two words differently, so it is worth checking before you book.</p>
<ul>
<li><strong>Indoor</strong> courts are inside a building. They are dry, out of the wind and usually warmer.</li>
<li><strong>Covered</strong> courts have a roof or canopy but open sides. They keep the rain off, but you will still feel the cold and the wind.</li>
<li><strong>Outdoor</strong> courts have neither. Most are floodlit, so you can play after dark, but rain can stop play.</li>
</ul>
<h2>Indoor courts</h2>
<ul>
<li><strong>Play Padel Meadowhall, Sheffield:</strong> eight indoor courts on Vulcan Road, opened in autumn 2026.</li>
<li><strong>Club de Padel Sheffield:</strong> five indoor courts in a converted warehouse in Neepsend.</li>
<li><strong>Padel 18, Dronfield:</strong> four indoor doubles courts and one singles court, just over the Derbyshire border from south Sheffield.</li>
</ul>
<h2>Covered courts</h2>
<ul>
<li><strong>Play Padel Sheffield:</strong> three doubles courts and one singles court under cover at Abbeydale.</li>
<li><strong>Courtside Hillsborough Park, Sheffield:</strong> two covered, floodlit courts in the park.</li>
</ul>
<h2>Outdoor courts</h2>
<p>Barnsley Padel Club at Shaw Lane has four floodlit outdoor courts. They are open all year, but check the forecast before you book.</p>
<h2>Getting a court in winter</h2>
<ul>
<li>Indoor weekday evenings fill up first once the clocks go back. Book as far ahead as the venue allows.</li>
<li>Early mornings and weekday daytimes are easier to get and often cheaper.</li>
<li>Wear layers for covered courts. You warm up quickly, but the first ten minutes are cold.</li>
</ul>
<p>Addresses, access details and booking links are on our <a href="/padel-courts/sheffield/">Sheffield</a>, <a href="/padel-courts/dronfield/">Dronfield</a>, <a href="/padel-courts/barnsley/">Barnsley</a> and <a href="/padel-courts/doncaster/">Doncaster</a> pages, or see every listing in <a href="/padel-courts/south-yorkshire/">South Yorkshire</a>.</p>
"""},
    {
        "slug": "how-padel-took-off-in-sheffield", "date": "2026-11-28",
        "title": "How padel took off in Sheffield in under three years",
        "desc": "From one court at a tennis club in 2024 to indoor centres and a city league: a short timeline of padel in Sheffield.",
        "body": """
<p>At the start of 2024 there was nowhere to play padel in Sheffield. By the end of 2026 the city had indoor centres, park courts and its own league. Here is how it happened.</p>
<h2>2024: the first court</h2>
<p>The first padel court in the city opened in April 2024 at Ecclesall Lawn Tennis Club, according to <a href="https://www.thestar.co.uk/sport/sheffield-padel-boom-continues-as-50-teams-prepare-for-new-winter-league-9353167" rel="noopener">The Star</a>. Like many early UK courts, it was added to an existing tennis club.</p>
<h2>2025: dedicated clubs arrive</h2>
<p>In March 2025, Play Padel Sheffield opened at Abbeydale as the city's first dedicated padel venue, with courts under cover. Its founder told <a href="https://www.hellorayo.co.uk/greatest-hits/south-yorkshire/news/play-padel-demand-for-courts-south-yorkshire-north-derbyshire" rel="noopener">Hits Radio</a> a year later that more than 6,000 people had come through the doors.</p>
<p>That September, Club de Padel opened five indoor courts in a converted warehouse in Neepsend, with bookings through Playtomic, as its developer <a href="https://www.capitalandcentric.com/journal/club-de-padel-sheffield" rel="noopener">announced</a> at the time.</p>
<h2>2026: parks, a league and Meadowhall</h2>
<p>Padel reached the city's parks with two covered, floodlit courts at the new activity hub in Hillsborough Park, a project <a href="https://www.lta.org.uk/what-we-do/lta-tennis-foundation/news/official-opening-of-hillsborough-park-activity-hub-marks-major-investment-in-sheffield-community-sport-and-recreation" rel="noopener">backed by the LTA</a>.</p>
<p>In the autumn, Play Padel opened a second venue at Meadowhall with eight indoor courts, which <a href="https://www.thestar.co.uk/business/padel-venue-to-open-at-meadowhall-in-sheffield-as-craze-continues-to-grow-9140932" rel="noopener">The Star</a> reported would include a cafe, bar and warm-up gym.</p>
<p>The clearest sign of how far things have come is the volunteer-run Sheffield and District Padel League. Its summer pilot had around 130 players at two venues. The winter season has 50 teams and almost 500 players across eight venues, The Star reported.</p>
<h2>Where to play now</h2>
<p>Our <a href="/padel-courts/sheffield/">Sheffield page</a> lists the city's venues with court details and booking links. New to the game? Start with <a href="/guides/what-is-padel/">what padel is</a> and the <a href="/guides/padel-rules/">rules and scoring</a>.</p>
"""},
]

# ---------------------------------------------------------------- templates
# Brand: floodlit indoor court at night. Dark base, electric court blue, ball-volt accent, Archivo italic caps.
CSS = """
@font-face{font-family:"Archivo";font-style:normal;font-display:swap;font-weight:100 900;font-stretch:62% 125%;src:url(/archivo.woff2) format("woff2-variations")}
@font-face{font-family:"Archivo";font-style:italic;font-display:swap;font-weight:100 900;font-stretch:62% 125%;src:url(/archivo-italic.woff2) format("woff2-variations")}
:root{--night:#0c1115;--panel:#161d23;--chalk:#f1f5f2;--soft:#cdd7dc;--mute:#9eabb4;--volt:#d2ff3c;--court:#2463ff;--ice:#dde9ee;--rule:rgba(255,255,255,.15)}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth;background:var(--night)}
body{margin:0;font:400 18px/1.6 "Archivo",system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;color:var(--chalk);background:var(--night)}
a{color:var(--chalk);text-decoration-color:var(--volt);text-underline-offset:4px;text-decoration-thickness:2px}
a:hover{color:var(--volt)}
:focus-visible{outline:3px solid var(--volt);outline-offset:3px}
.wrap{max-width:1160px;margin:0 auto;padding:0 28px}
h1,h2,h3,.brand,.mega{font-style:italic;font-weight:900;text-transform:uppercase;line-height:.95;letter-spacing:-.015em;margin:0}

header.site{position:relative;z-index:3}
header.site .wrap{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px 28px;padding-top:22px;padding-bottom:22px}
.brand{display:inline-flex;align-items:center;gap:10px;color:var(--chalk);text-decoration:none;font-size:1.45rem}
.brand:hover{color:var(--chalk)}
.brand svg{width:26px;height:26px;flex:none}
.brand small{font-size:.62em;font-weight:700;color:var(--mute);letter-spacing:.02em;margin-left:2px}
nav{display:flex;flex-wrap:wrap;gap:6px 30px}
nav a{color:var(--chalk);text-decoration:none;font-weight:700;font-size:.9rem;text-transform:uppercase;letter-spacing:.06em;padding:6px 0;border-bottom:2px solid transparent}
nav a:hover{color:var(--volt)}
nav a[aria-current]{border-bottom-color:var(--volt)}

.btn{display:inline-block;background:var(--volt);color:var(--night);text-decoration:none;border:2px solid var(--volt);border-radius:12px;padding:14px 24px;font-weight:800;font-size:.95rem;line-height:1.2;text-transform:uppercase;letter-spacing:.04em}
.btn:hover{background:var(--chalk);border-color:var(--chalk);color:var(--night)}
.btn.ghost{background:transparent;color:var(--chalk);border-color:rgba(255,255,255,.45)}
.btn.ghost:hover{background:var(--chalk);border-color:var(--chalk);color:var(--night)}

/* hero: a floodlit court receding into the dark */
.hero{position:relative;overflow:hidden;text-align:center;margin-top:-84px;padding-top:84px;background:radial-gradient(ellipse 75% 46% at 50% 100%,rgba(36,99,255,.62),rgba(36,99,255,0) 72%),var(--night)}
.hero .wrap{position:relative;z-index:2;padding-top:48px}
.hero h1{font-size:clamp(3.1rem,8.6vw,7rem);line-height:.88;max-width:15ch;margin:0 auto 26px;text-shadow:0 6px 40px rgba(12,17,21,.6)}
.hero p{font-size:clamp(1.05rem,1.7vw,1.3rem);max-width:44ch;margin:0 auto 30px;color:var(--soft)}
.btns{display:flex;flex-wrap:wrap;gap:14px;justify-content:center}
.stage{position:relative;height:clamp(190px,30vw,400px);perspective:900px;perspective-origin:50% 0;margin-top:34px;z-index:1}
.stage svg{position:absolute;left:50%;bottom:0;width:clamp(330px,60vw,820px);margin-left:calc(clamp(330px,60vw,820px)/-2);transform:rotateX(68deg);transform-origin:50% 100%;-webkit-mask-image:linear-gradient(to bottom,transparent 0,#000 46%);mask-image:linear-gradient(to bottom,transparent 0,#000 46%)}
.stage .surf{fill:var(--court)}
.stage .ln{fill:none;stroke:#fff;stroke-width:2.2}
.stage .net{stroke:#fff;stroke-width:5}
.ballwrap{position:absolute;left:57%;bottom:30%;width:clamp(14px,1.8vw,22px);aspect-ratio:1}
.ballwrap i{position:absolute;inset:0;border-radius:50%;background:var(--volt);box-shadow:0 0 26px rgba(210,255,60,.75);animation:drop 1.5s cubic-bezier(.33,0,.67,1) .2s both}
.ballwrap::after{content:"";position:absolute;left:-10%;right:-10%;bottom:-30%;height:34%;border-radius:50%;background:rgba(5,14,40,.6);filter:blur(2px)}
@keyframes drop{0%{transform:translateY(-240px);opacity:0}12%{opacity:1}42%{transform:translateY(0)}64%{transform:translateY(-70px)}84%{transform:translateY(0)}92%{transform:translateY(-14px)}100%{transform:translateY(0)}}

.band{position:relative;margin-top:-84px;padding-top:84px;border-bottom:1px solid var(--rule);background:radial-gradient(ellipse 55% 120% at 100% 0,rgba(36,99,255,.5),rgba(36,99,255,0) 70%),var(--night)}
.band .wrap{padding-top:40px;padding-bottom:52px}
.band h1{font-size:clamp(2.4rem,6.6vw,5rem);max-width:17ch;margin-bottom:18px}
h1,h2,h3{overflow-wrap:break-word}
.band .lede{font-size:1.15rem;max-width:60ch;margin:0;color:var(--soft)}
.crumbs{font-size:.9rem;margin:0 0 24px;color:var(--mute)}
.crumbs a{color:var(--soft);text-decoration-thickness:1px;text-decoration-color:var(--mute)}

main.inner{padding:60px 0 96px}
.sec{padding:80px 0}
.sec.light{background:var(--ice);color:var(--night)}
h2{font-size:clamp(1.9rem,4.4vw,3.2rem);margin-bottom:28px}
main.inner h2:not(:first-child){margin-top:76px}
h3{font-size:1.5rem;line-height:1}

.rows{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:56px;border-top:2px solid var(--chalk)}
.rows a{display:grid;grid-template-columns:1fr auto;align-items:center;gap:2px 16px;padding:18px 2px;border-bottom:1px solid var(--rule);text-decoration:none;color:var(--chalk)}
.rows strong{font-style:italic;font-weight:900;text-transform:uppercase;font-size:1.5rem;line-height:1.1;letter-spacing:-.01em}
.rows small{grid-column:1;color:var(--mute);font-size:.95rem}
.rows .n{grid-column:2;grid-row:1/span 2;width:2.6rem;height:2.6rem;border-radius:50%;background:var(--volt);color:var(--night);display:grid;place-items:center;font-weight:800;font-size:1.05rem}
.rows a:hover strong{color:var(--volt)}
.rows.guides strong{font-style:normal;text-transform:none;font-weight:700;font-size:1.2rem;line-height:1.25}
.light .rows{border-top-color:var(--night)}
.light .rows a{color:var(--night);border-bottom-color:rgba(12,17,21,.18)}
.light .rows small{color:#44525c}
.light .rows a:hover strong{color:var(--court)}

.venue{background:var(--panel);border-radius:18px;padding:28px 30px 30px;margin:0 0 18px}
.venue h3 a{text-decoration-thickness:2px}
.venue .top{display:flex;flex-wrap:wrap;gap:14px 24px;align-items:center;justify-content:space-between;margin-bottom:20px}
.venue dl{display:grid;grid-template-columns:1.1fr 1.4fr 1fr;gap:6px 30px;margin:0}
.venue dl div{border-top:1px solid var(--rule);padding-top:12px}
.venue dt{color:var(--mute);font-size:.88rem}
.venue dd{margin:0;font-weight:500}
.venue .note{font-size:.95rem;background:rgba(210,255,60,.09);border-left:3px solid var(--volt);border-radius:0 8px 8px 0;padding:9px 14px;margin:18px 0 0}
.checked{font-size:.93rem;color:var(--mute);margin-top:32px}
.faq{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}
.faq div{background:var(--panel);border-radius:18px;padding:24px 26px}
.faq h3{font-style:normal;text-transform:none;font-weight:700;font-size:1.15rem;line-height:1.25;letter-spacing:0;margin-bottom:10px}
.faq p{margin:0;color:var(--soft)}
td a,th a{font-weight:600}
figure.pic{margin:30px 0;max-width:720px}
figure.pic img{display:block;width:100%;height:auto;border-radius:16px;border:1px solid var(--rule)}
figure.pic figcaption{font-size:.9rem;color:var(--mute);margin-top:8px}
figure.pic.logo{max-width:220px}

article{max-width:70ch;color:var(--soft)}
article p,article li{font-size:1.08rem}
article strong{color:var(--chalk)}
article h2{font-size:1.75rem;margin-bottom:14px;color:var(--chalk)}
article h2:not(:first-child){margin-top:48px}
article li{margin:6px 0}
.tablewrap{overflow-x:auto;background:var(--panel);border-radius:16px;margin:22px 0}
table{border-collapse:collapse;width:100%;font-size:1rem}
th,td{border-bottom:1px solid var(--rule);padding:13px 16px;text-align:left;vertical-align:top}
tr:last-child th,tr:last-child td{border-bottom:0}
thead th{font-weight:800;color:var(--volt);text-transform:uppercase;font-style:italic}
tbody th{font-weight:600;color:var(--mute)}

.enquiry{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:60px;align-items:start}
.enquiry ul{padding-left:20px;margin:0;color:var(--soft)}
.enquiry li{margin:8px 0;font-size:1.08rem}
.card-form{background:var(--panel);border-radius:18px;padding:30px}
.card-form label{display:block;font-weight:700;font-size:.97rem;margin:18px 0 7px}
.card-form label:first-of-type{margin-top:0}
.card-form label span{font-weight:400;color:var(--mute)}
.card-form input[type=text],.card-form input[type=email],.card-form textarea{width:100%;font:inherit;font-size:16px;color:var(--chalk);background:var(--night);border:2px solid var(--rule);border-radius:10px;padding:12px 14px}
.card-form textarea{resize:vertical;min-height:130px}
.card-form ::placeholder{color:var(--mute)}
.card-form input:focus,.card-form textarea:focus{outline:none;border-color:var(--volt)}
.money{display:flex;align-items:center;background:var(--night);border:2px solid var(--rule);border-radius:10px}
.money:focus-within{border-color:var(--volt)}
.money span{padding:0 2px 0 14px;font-weight:700;color:var(--mute)}
.money input[type=text]{border:0;background:transparent;padding-left:6px}
.card-form button{width:100%;cursor:pointer;font-family:inherit;font-size:1rem;padding:16px;margin-top:26px}
.card-form .small{font-size:.87rem;color:var(--mute);margin:14px 0 0;text-align:center}
.hp{position:absolute;left:-9999px}
.cookie{position:fixed;left:16px;bottom:16px;z-index:50;max-width:calc(100% - 32px);display:flex;flex-wrap:wrap;align-items:center;gap:6px 16px;background:var(--panel);border:1px solid var(--rule);border-radius:14px;padding:10px 12px 10px 16px;box-shadow:0 14px 40px rgba(0,0,0,.5);font-size:.9rem}
.cookie p{margin:0;color:var(--soft)}
.cookie a{color:var(--soft);text-decoration-thickness:1px}
.cookie-btns{display:flex;gap:6px}
.cookie button{cursor:pointer;font:inherit;font-weight:700;color:var(--chalk);background:transparent;border:1px solid var(--rule);border-radius:9px;padding:6px 12px}
.cookie button:hover{border-color:var(--chalk)}
.cookie button[data-c=close]{background:var(--volt);border-color:var(--volt);color:var(--night)}

footer.site{background:var(--court);color:#fff;padding:64px 0 48px;overflow:hidden}
.mega{font-size:clamp(3.2rem,14.5vw,11.5rem);line-height:.8;letter-spacing:-.04em;margin:0 0 48px -.04em;color:#fff}
footer.site .cols{display:grid;grid-template-columns:1.3fr 1fr;gap:28px 56px}
footer.site p{margin:0;max-width:52ch}
footer.site p.mega{margin:0 0 clamp(26px,4vw,52px) -.04em;max-width:none}
footer.site ul{list-style:none;margin:0;padding:0;columns:2;column-gap:32px}
footer.site li{margin:0 0 10px}
footer.site a{color:#fff;text-decoration-color:rgba(255,255,255,.6);font-weight:600}
footer.site a:hover{color:var(--volt)}

@media(max-width:820px){
.rows{grid-template-columns:1fr}
.faq{grid-template-columns:1fr}
.venue dl{grid-template-columns:1fr}
.enquiry{grid-template-columns:1fr;gap:30px}
footer.site .cols{grid-template-columns:1fr}
.hero,.band{margin-top:-118px;padding-top:118px}
.hero .wrap{padding-top:36px}
.sec{padding:56px 0}
main.inner{padding:44px 0 68px}
.venue{padding:22px 20px 24px}
}
@media(max-width:480px){.wrap{padding:0 20px}.brand{font-size:1.25rem}nav{gap:2px 15px;flex-wrap:nowrap}nav a{font-size:.74rem;letter-spacing:.02em;white-space:nowrap}.venue .btn,.btns .btn{width:100%;text-align:center}.rows strong{font-size:1.3rem}}
@media(max-width:350px){nav{flex-wrap:wrap}}
@media(prefers-reduced-motion:reduce){.ballwrap i{animation:none}html{scroll-behavior:auto}}
"""

BALL = '<svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="15" fill="#d2ff3c"/><path d="M5 6.5c5 4 5 15 0 19M27 6.5c-5 4-5 15 0 19" fill="none" stroke="#0c1115" stroke-width="2.2" stroke-linecap="round"/></svg>'
FAVICON = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#0c1115"/><circle cx="16" cy="16" r="10.5" fill="#d2ff3c"/><path d="M8.6 9.2c3.6 3 3.6 10.6 0 13.6M23.4 9.2c-3.6 3-3.6 10.6 0 13.6" fill="none" stroke="#0c1115" stroke-width="1.8" stroke-linecap="round"/></svg>'
# Padel court seen from behind the back wall, 10 m wide x 20 m long: service lines 6.95 m from the net.
COURT = ('<div class="stage" aria-hidden="true"><svg viewBox="0 0 200 400"><rect class="surf" width="200" height="400"/>'
         '<rect class="ln" x="2" y="2" width="196" height="396"/><line class="ln" x1="2" y1="61" x2="198" y2="61"/>'
         '<line class="ln" x1="2" y1="339" x2="198" y2="339"/><line class="ln" x1="100" y1="61" x2="100" y2="339"/>'
         '<line class="net" x1="0" y1="200" x2="200" y2="200"/></svg><span class="ballwrap"><i></i></span></div>')

GA_ID = "G-BFH42K9SWF"
# Analytics is on by default (statistics only, no ad features). Visitors can opt out; the choice is kept in localStorage.
SITE_JS = """(function(){
var ID='%s',K='g2p-consent';
function get(){try{return localStorage.getItem(K)}catch(e){return null}}
function set(v){try{localStorage.setItem(K,v)}catch(e){}}
function load(){
  if(window.__g2pGa)return;window.__g2pGa=true;
  window['ga-disable-'+ID]=false;
  window.dataLayer=window.dataLayer||[];
  window.gtag=function(){dataLayer.push(arguments)};
  gtag('js',new Date());
  gtag('config',ID,{allow_google_signals:false,allow_ad_personalization_signals:false});
  var s=document.createElement('script');s.async=true;
  s.src='https://www.googletagmanager.com/gtag/js?id='+ID;document.head.appendChild(s);
}
function stop(){
  window['ga-disable-'+ID]=true;
  document.cookie.split(';').forEach(function(c){
    var n=c.split('=')[0].trim();
    if(n.indexOf('_ga')===0){
      var d=location.hostname.replace(/^www\\./,'');
      document.cookie=n+'=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/;domain=.'+d;
      document.cookie=n+'=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/';
    }
  });
}
function notice(){
  var old=document.querySelector('.cookie');if(old)old.remove();
  var off=get()==='no';
  var b=document.createElement('div');b.className='cookie';b.setAttribute('role','status');
  b.innerHTML='<p>'+(off?'Analytics is off for you on this site.':'We use a cookie to see which pages people find useful. Is that OK?')+' <a href="/about.html#cookies">More about cookies</a></p>'+
    '<div class="cookie-btns">'+(off?'<button type="button" data-c="on">Turn on</button>':'<button type="button" data-c="no">No thanks</button>')+
    '<button type="button" data-c="close">'+(off?'Close':'That\\'s fine')+'</button></div>';
  b.addEventListener('click',function(e){
    var v=e.target.getAttribute&&e.target.getAttribute('data-c');if(!v)return;
    if(v==='no'){set('no');stop()}
    else if(v==='on'){set('ok');load()}
    else if(get()!=='no'){set('ok')}
    b.remove();
  });
  document.body.appendChild(b);
}
var c=get();
if(c==='no'){window['ga-disable-'+ID]=true}else{load();if(c!=='ok'&&c!=='yes'){notice()}}
document.addEventListener('click',function(e){
  var t=e.target.closest&&e.target.closest('[data-cookie-settings]');
  if(t){e.preventDefault();notice()}
});
})();
""" % GA_ID

def e(s):
    return html.escape(s, quote=True)

# Images are drawn by images.py into <site>/img/. A page only uses an image that exists on disk.
IMG_DIR = None

def has_img(name):
    return bool(IMG_DIR) and (IMG_DIR / name).is_file()

def pic(name, alt, caption, w=1200, h=630, cls=""):
    if not has_img(name):
        return ""
    return (f'<figure class="pic{" " + cls if cls else ""}"><img src="/img/{name}" alt="{e(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async">'
            f"<figcaption>{e(caption)}</figcaption></figure>")

def og(name):
    return f"/img/{name}" if has_img(name) else "/og.png"

def plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"

def kind(v):
    c = v["courts"].lower()
    if "indoor" in c:
        return "indoor"
    if any(w in c for w in ("covered", "under cover", "roofed", "canop")):
        return "covered"
    if "outdoor" in c:
        return "outdoor"
    return "unknown"

def members_only(v):
    a = v["access"].lower()
    return a.startswith("david lloyd members") or a.startswith("members")

def is_open(v):
    return v.get("open", True)

def names(vs):
    n = [v["name"] for v in vs]
    return n[0] if len(n) == 1 else ", ".join(n[:-1]) + " and " + n[-1]

def region_slug(r):
    return r.lower().replace(" ", "-")

def plain_name(v):
    return re.sub(r"\s*\(planned\)$", "", v["name"])

def venue_slug(v):
    return re.sub(r"[^a-z0-9]+", "-", v["name"].lower().replace("'", "")).strip("-")

def venue_path(t, v):
    return f"/padel-courts/{t['slug']}/{venue_slug(v)}/"

def venue_card(v, heading):
    note = f'<p class="note">{e(v["note"])}</p>' if v.get("note") else ""
    return f"""<section class="venue">
<div class="top">{heading}<a class="btn" href="{e(v['url'])}" rel="noopener">{e(v['link'])}</a></div>
<dl><div><dt>Where</dt><dd>{e(v['where'])}</dd></div><div><dt>Courts</dt><dd>{e(v['courts'])}</dd></div><div><dt>Access</dt><dd>{e(v['access'])}</dd></div></dl>
{note}</section>"""

def venue_faqs(t, v):
    """Questions answered only from what the listing states."""
    N, T = plain_name(v), t["name"]
    out = [(f"Where is {N}?", f"We list the location as {v['where']}. It is on our {T} page, in {t['region']}.")]
    if not is_open(v):
        out.append((f"Is {N} open?", (v.get("note") or "It was not confirmed as open when we last checked.") +
                    f" We last checked in {CHECKED}."))
        return out
    k = kind(v)
    out.append((f"Are the courts at {N} indoor?", {
        "indoor": f"Yes. Our listing shows indoor courts: {v['courts']}.",
        "covered": f"They are covered, not fully indoor. Our listing shows: {v['courts']}. Covered courts keep the rain off but usually have open sides.",
        "outdoor": f"No. Our listing shows outdoor courts: {v['courts']}. Check the forecast before you book.",
        "unknown": f"We could not confirm whether the courts are indoor, covered or outdoor. Our listing shows: {v['courts']}. Check with the venue.",
    }[k]))
    if members_only(v):
        a = f"The courts are for members. We list access as: {v['access']}. Ask the club about guest or trial options."
    elif v["access"].lower().startswith("check"):
        a = "We could not confirm who can book. Check with the venue before you travel."
    else:
        a = f"No. We list access as: {v['access']}."
    out.append((f"Do I need to be a member to play at {N}?", a))
    a = f"Use the \"{v['link']}\" link on this page, which goes to the venue's booking or information page."
    if "playtomic" in (v["link"] + v["access"] + v["url"]).lower():
        a += " Bookings are taken through Playtomic."
    a += " We do not take bookings ourselves. Courts are usually booked for 60 or 90 minutes, and the cost is split between four players."
    out.append((f"How do I book a court at {N}?", a))
    return out

def venue_page(t, v, by_slug):
    path = venue_path(t, v)
    N, T = plain_name(v), t["name"]
    tpath = f"/padel-courts/{t['slug']}/"
    items = [("Home", "/"), ("Padel courts", "/padel-courts/")]
    if t["region"] in county_towns():
        items.append((t["region"], f"/padel-courts/{region_slug(t['region'])}/"))
    items += [(T, tpath), (v["name"], path)]
    k = kind(v)
    if not is_open(v):
        status = f"{N} was not confirmed as open when we last checked, so treat the details above as provisional."
    else:
        status = {"indoor": "It has indoor courts, so play goes ahead in any weather.",
                  "covered": "Its courts are covered, which keeps the rain off.",
                  "outdoor": "Its courts are outdoors.",
                  "unknown": "Check with the venue whether the courts are indoor, covered or outdoor."}[k]
    b = [f"<h2>Court details</h2>", venue_card(v, f"<h3>{e(N)}</h3>"),
         f'<p class="checked">Details last checked: {CHECKED}. Something changed? <a href="mailto:{CONTACT}">Tell us</a>.</p>',
         f'<article><p>{e(N)} is {"the only padel venue" if len(t["venues"]) == 1 else "one of " + plural(len(t["venues"]), "padel venue")} on our <a href="{tpath}">{e(T)} page</a>. {e(status)}</p>'
         f"<p>{SITE} is an independent guide. We do not run {e(N)} and we do not take bookings for it. " +
         ("To book, or to check prices and opening times, use the venue's own page through the link above.</p></article>" if is_open(v)
          else "For the latest on whether it has opened, use the link above.</p></article>")]
    qa = venue_faqs(t, v)
    b.append(f"<h2>Questions about {e(N)}</h2>")
    b.append('<div class="faq">' + "".join(f"<div><h3>{e(q)}</h3><p>{e(a)}</p></div>" for q, a in qa) + "</div>")
    others = [o for o in t["venues"] if o is not v]
    if others:
        b.append(f"<h2>Other padel venues in {e(T)}</h2>")
        b.append('<ul class="rows guides">' + "".join(
            f'<li><a href="{venue_path(t, o)}"><strong>{e(o["name"])}</strong><small>{e(o["courts"])}</small></a></li>' for o in others) + "</ul>")
    b.append("<h2>New to padel?</h2>")
    b.append('<article><p>Most venues hire rackets, so you only need trainers and sports kit. Read <a href="/guides/first-padel-game-what-to-bring/">what to wear and bring</a>, the <a href="/guides/padel-rules/">rules and scoring</a>, and <a href="/guides/how-to-book-a-padel-court/">how court booking works</a>.</p></article>')
    b.append("<h2>Padel courts nearby</h2>")
    b.append(town_rows([t] + [by_slug[x] for x in t["near"]]))
    schema = {"@context": "https://schema.org", "@graph": [
        crumb_schema(items),
        {"@type": "SportsActivityLocation", "name": N, "address": v["where"], "sport": "Padel", "sameAs": v["url"]},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}]}
    if is_open(v):
        title = f"{N}: Padel Courts, Access and Booking in {T} | {SITE}"
        desc = f"{N}, {T}: {v['courts']}. {v['access']}. Location, court details and a link to the venue, from an independent guide."
    else:
        title = f"{N}, {T}: Padel Courts Not Yet Confirmed Open | {SITE}"
        desc = f"{N}, {T}: {v['courts']}. Not confirmed as open when we last checked. What we know, from an independent guide."
    top = band(items, v["name"], e(f"Padel in {T}, {t['region']}: court details, who can play and where to book."))
    return path, page(path, title, desc, "\n".join(b), schema, top, "courts", image=og(f"padel-courts-{t['slug']}.png"))

def faqs(t):
    """Questions answered only from what the listings state."""
    vs = [v for v in t["venues"] if is_open(v)]
    if not vs:
        return []
    T = t["name"]
    out = []
    pending = [v for v in t["venues"] if not is_open(v)]
    a = f"We list {plural(len(vs), 'venue')} in {T}: {names(vs)}."
    if pending:
        a += f" {names(pending)} {'was' if len(pending) == 1 else 'were'} not confirmed as open when we last checked."
    out.append((f"Where can I play padel in {T}?", a))
    indoor = [v for v in vs if kind(v) == "indoor"]
    covered = [v for v in vs if kind(v) == "covered"]
    if indoor:
        a = f"Yes. {names(indoor)} {'has' if len(indoor) == 1 else 'have'} indoor courts."
        if covered:
            a += f" {names(covered)} {'has' if len(covered) == 1 else 'have'} covered courts, which also play in the rain."
    elif covered:
        a = (f"We could not confirm fully indoor courts in {T}, but {names(covered)} "
             f"{'has' if len(covered) == 1 else 'have'} covered courts that play in most weather.")
    elif all(kind(v) == "outdoor" for v in vs):
        a = f"{names(vs)} {'has' if len(vs) == 1 else 'have'} outdoor courts, so check the forecast before you book."
    else:
        a = f"We could not confirm indoor courts at the venues we list in {T}. Check with the venue before you book."
    out.append((f"Is there indoor padel in {T}?", a))
    pay = [v for v in vs if not members_only(v) and not v["access"].lower().startswith("check")]
    mem = [v for v in vs if members_only(v)]
    if pay:
        a = f"No. {names(pay)} {'takes' if len(pay) == 1 else 'take'} bookings from non-members."
        if mem:
            a += f" {names(mem)} {'is' if len(mem) == 1 else 'are'} for members."
    elif mem:
        a = f"The venues we list in {T} are members' clubs. Ask the club about guest or trial options."
    else:
        a = f"It depends on the venue. Check with the club before you travel."
    out.append((f"Do I need a membership to play padel in {T}?", a))
    pt = [v for v in vs if "playtomic" in (v["link"] + v["access"] + v["url"]).lower()]
    a = "Each listing on this page links to the venue's booking or information page."
    if pt:
        a += f" {names(pt)} {'takes' if len(pt) == 1 else 'take'} bookings through Playtomic."
    a += " Courts are usually booked for 60 or 90 minutes, and the cost is split between four players."
    out.append((f"How do I book a padel court in {T}?", a))
    return out

def county_towns():
    groups = {}
    for t in TOWNS:
        groups.setdefault(t["region"], []).append(t)
    return {r: sorted(ts, key=lambda t: t["name"]) for r, ts in groups.items() if len(ts) >= 2}


def page(path, title, desc, body, schema=None, top="", nav="", raw=False, image="/og.png"):
    canonical = DOMAIN + path
    ld = ""
    if schema:
        ld = '<script type="application/ld+json">' + json.dumps(schema, ensure_ascii=False) + "</script>\n"
    main = f"<main>\n{body}\n</main>" if raw else f'<main class="inner"><div class="wrap">\n{body}\n</div></main>'
    def cur(key):
        return ' aria-current="page"' if nav == key else ""
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITE}">
<meta property="og:image" content="{DOMAIN}{image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0c1115">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preload" href="/archivo-italic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/style.css">
<script src="/site.js" defer></script>
{ld}</head>
<body>
<header class="site"><div class="wrap">
<a class="brand" href="/">{BALL}<span>go2padel<small>.co.uk</small></span></a>
<nav aria-label="Main"><a href="/padel-courts/"{cur("courts")}>Find a court</a><a href="/guides/"{cur("guides")}>Guides</a><a href="/about/"{cur("about")}>About</a><a href="/domain/"{cur("domain")}>Domain enquiry</a></nav>
</div></header>
{top}{main}
<footer class="site"><div class="wrap">
<p class="mega">go2padel</p>
<div class="cols"><p>An independent guide to padel courts and clubs in the UK. Venue details were last checked in {CHECKED}. Always confirm prices and opening times with the venue.</p>
<ul><li><a href="/padel-courts/">Padel courts</a></li><li><a href="/guides/">Guides</a></li><li><a href="/blog/">Blog</a></li><li><a href="/about/">About</a></li><li><a href="mailto:{CONTACT}">Suggest a venue</a></li><li><a href="/domain/">Domain enquiries</a></li><li><a href="/about.html#cookies" data-cookie-settings>Cookie settings</a></li></ul></div>
</div></footer>
</body>
</html>
"""

def crumbs(items):
    parts = [f'<a href="{href}">{e(name)}</a>' for name, href in items[:-1]]
    parts.append(e(items[-1][0]))
    return '<p class="crumbs">' + " / ".join(parts) + "</p>"

def band(items, h1, lede=""):
    l = f'<p class="lede">{lede}</p>' if lede else ""
    return f'<section class="band"><div class="wrap">{crumbs(items)}<h1>{e(h1)}</h1>{l}</div></section>\n'

def crumb_schema(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": DOMAIN + h}
        for i, (n, h) in enumerate(items)]}

def town_rows(towns, region=True):
    out = []
    for t in towns:
        n = len(t["venues"])
        sub = f"{t['region']}, {plural(n, 'venue')}" if region else plural(n, "venue")
        out.append(f'<li><a href="/padel-courts/{t["slug"]}/"><strong>{e(t["name"])}</strong><small>{e(sub)}</small>'
                   f'<span class="n" aria-hidden="true">{n}</span></a></li>')
    return '<ul class="rows">' + "".join(out) + "</ul>"

def guide_rows():
    return '<ul class="rows guides">' + "".join(
        f'<li><a href="/guides/{g["slug"]}/"><strong>{e(g["title"])}</strong><small>{e(g["desc"])}</small></a></li>'
        for g in GUIDES) + "</ul>"

def town_page(t, by_slug):
    path = f"/padel-courts/{t['slug']}/"
    n = len(t["venues"])
    title = (t.get("title") or f"Padel Courts in {t['name']}: {n} Place{'s' if n != 1 else ''} to Play") + f" | {SITE}"
    desc = t.get("desc") or (f"Where to play padel in {t['name']}, {t['region']}: " +
                             ", ".join(v["name"] for v in t["venues"][:4]) + ". Courts, access and booking links.")
    items = [("Home", "/"), ("Padel courts", "/padel-courts/")]
    if t["region"] in county_towns():
        items.append((t["region"], f"/padel-courts/{region_slug(t['region'])}/"))
    items.append((t["name"], path))
    qa = faqs(t)
    b = [f"<h2>Where to play padel in {e(t['name'])}</h2>"]
    for v in t["venues"]:
        b.append(venue_card(v, f'<h3><a href="{venue_path(t, v)}">{e(v["name"])}</a></h3>'))
    b.append(f'<p class="checked">Details last checked: {CHECKED}. Know a court we have missed? <a href="mailto:{CONTACT}">Tell us</a>.</p>')
    timg = f"padel-courts-{t['slug']}.png"
    head = t.get("h1") or "Padel courts in " + t["name"]
    b.append(pic(timg, f"{head}, {t['region']}: go2padel.co.uk court finder",
                 f"{head}: {plural(n, 'venue')} listed on go2padel.co.uk."))
    if qa:
        b.append(f"<h2>Questions about padel in {e(t['name'])}</h2>")
        b.append('<div class="faq">' + "".join(f"<div><h3>{e(q)}</h3><p>{e(a)}</p></div>" for q, a in qa) + "</div>")
    b.append(f"<h2>First time playing padel in {e(t['name'])}?</h2>")
    b.append('<article><p>Most venues hire rackets, so you only need trainers and sports kit. Read <a href="/guides/first-padel-game-what-to-bring/">what to wear and bring</a>, the <a href="/guides/padel-rules/">rules and scoring</a>, and <a href="/guides/how-to-book-a-padel-court/">how court booking works</a>.</p></article>')
    b.append("<h2>Padel courts nearby</h2>")
    b.append(town_rows([by_slug[s] for s in t["near"]]))
    schema = {"@context": "https://schema.org", "@graph": [
        crumb_schema(items),
        {"@type": "ItemList", "name": f"Padel courts in {t['name']}", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "item": {
                "@type": "SportsActivityLocation", "name": v["name"],
                "address": v["where"], "sport": "Padel", "url": v["url"]}}
            for i, v in enumerate(t["venues"])]}]}
    if qa:
        schema["@graph"].append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]})
    top = band(items, t.get("h1") or "Padel courts in " + t["name"], e(t["intro"]))
    return path, page(path, title, desc, "\n".join(b), schema, top, "courts", image=og(timg))

# guide slug: (insert after the first of this tag, image file, alt text, caption)
GUIDE_PICS = {
    "what-is-padel": ("</p>", "padel-court-dimensions.png",
        "Padel court dimensions diagram: 20 m long and 10 m wide, with the net, service lines, glass walls and mesh sides",
        "A padel court is 20 m long and 10 m wide, with glass at the back and mesh along the sides."),
    "padel-vs-tennis": ("</table>", "padel-court-dimensions.png",
        "Diagram of a padel court, 20 m by 10 m, enclosed by glass walls and metal mesh",
        "The padel court: 20 m by 10 m and enclosed, so the walls stay in play."),
    "how-to-choose-a-padel-racket": ("</ul>", "padel-racket-shapes.png",
        "Padel racket shapes compared: round, teardrop and diamond, showing where the sweet spot sits on each",
        "The three padel racket shapes and roughly where the sweet spot sits on each."),
}

def guide_page(g):
    path = f"/guides/{g['slug']}/"
    items = [("Home", "/"), ("Guides", "/guides/"), (g["title"], path)]
    body = g["body"].strip()
    gimg = None
    if g["slug"] in GUIDE_PICS:
        tag, name, alt, cap = GUIDE_PICS[g["slug"]]
        f = pic(name, alt, cap, 1200, 800)
        if f and tag in body:
            body = body.replace(tag, tag + "\n" + f, 1)
            gimg = f"/img/{name}"
    body = body.replace("<table>", '<div class="tablewrap"><table>').replace("</table>", "</table></div>")
    schema = {"@context": "https://schema.org", "@graph": [
        crumb_schema(items),
        {"@type": "Article", "headline": g["title"], "description": g["desc"],
         "dateModified": CHECKED_ISO, "datePublished": CHECKED_ISO, "image": DOMAIN + (gimg or "/og.png"),
         "mainEntityOfPage": DOMAIN + path, "publisher": {"@type": "Organization", "name": SITE}}]}
    return path, page(path, f"{g['title']} | {SITE}", g["desc"], f"<article>\n{body}\n</article>\n<h2>Find a court near you</h2>\n" + town_rows(sorted(TOWNS, key=lambda t: -len(t["venues"]))[:8]), schema,
                      band(items, g["title"], e(g["desc"])), "guides", image=gimg or "/og.png")

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

def nice_date(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {MONTHS[int(m) - 1]} {y}"

def post_rows(posts):
    return '<ul class="rows guides">' + "".join(
        f'<li><a href="/blog/{p["slug"]}/"><strong>{e(p["title"])}</strong><small>{nice_date(p["date"])}. {e(p["desc"])}</small></a></li>'
        for p in posts) + "</ul>"

def post_page(p):
    path = f"/blog/{p['slug']}/"
    items = [("Home", "/"), ("Blog", "/blog/"), (p["title"], path)]
    body = p["body"].strip().replace("<table>", '<div class="tablewrap"><table>').replace("</table>", "</table></div>")
    pimg = f"blog-{p['slug']}.png"
    lead = pic(pimg, f"{p['title']}: go2padel.co.uk padel blog", p["desc"])
    schema = {"@context": "https://schema.org", "@graph": [
        crumb_schema(items),
        {"@type": "Article", "headline": p["title"], "description": p["desc"],
         "datePublished": p["date"], "dateModified": p["date"], "image": DOMAIN + og(pimg),
         "mainEntityOfPage": DOMAIN + path, "publisher": {"@type": "Organization", "name": SITE}}]}
    others = [o for o in POSTS if o is not p][:4]
    more = ("\n<h2>More from the blog</h2>\n" + post_rows(others)) if others else ""
    return path, page(path, f"{p['title']} | {SITE}", p["desc"],
                      f'<article>\n<p class="checked" style="margin-top:0">Published {nice_date(p["date"])}</p>\n{lead}\n{body}\n</article>{more}', schema,
                      band(items, p["title"], e(p["desc"])), "guides", image=og(pimg))

def build(out):
    out = Path(out)
    global IMG_DIR
    IMG_DIR = out / "img"
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import images
        images.render(out, TOWNS, POSTS)
    except Exception as ex:  # images are optional: never fail the build over them
        print(f"images: skipped ({ex})")
    by_slug = {t["slug"]: t for t in TOWNS}
    for t in TOWNS:
        for s in t["near"]:
            assert s in by_slug, f"{t['slug']}: unknown nearby town {s}"
    pages = {}
    total = sum(len(t["venues"]) for t in TOWNS)
    towns_sorted = sorted(TOWNS, key=lambda t: t["name"])

    hero = f"""<section class="hero"><div class="wrap">
<h1>Find a padel court near you</h1>
<p>{total} venues in {len(TOWNS)} towns and cities across the North and the Midlands. Court details, who can play and where to book.</p>
<div class="btns"><a class="btn" href="#towns">Choose your town</a><a class="btn ghost" href="/guides/what-is-padel/">New to padel?</a></div>
</div>{COURT}</section>
"""
    body = ('<section class="sec" id="towns"><div class="wrap"><h2>Padel courts by town</h2>' + town_rows(towns_sorted) + '<p class="checked">Browse by county: ' + ", ".join(f'<a href="/padel-courts/{region_slug(r)}/">{e(r)}</a>' for r in sorted(county_towns())) + ".</p></div></section>"
            '<section class="sec light"><div class="wrap"><h2>New to padel? Start here</h2>' + guide_rows() + "</div></section>"
            '<section class="sec"><div class="wrap"><h2>Latest from the blog</h2>' + post_rows(sorted(POSTS, key=lambda p: p["date"], reverse=True)[:4]) +
            '<p class="checked"><a href="/blog/">All blog posts</a></p></div></section>')
    pages["/"] = page("/", f"Padel Courts Near You: UK Court Finder and Guides | {SITE}",
                      "Find padel courts and clubs in Sheffield, Leeds, Manchester, Birmingham and across the North and the Midlands, with booking links and beginner guides.",
                      body, {"@context": "https://schema.org", "@graph": [
                          {"@type": "WebSite", "name": SITE, "alternateName": ["go2padel", "Go2Padel UK court finder"], "url": DOMAIN + "/"},
                          {"@type": "Organization", "name": SITE, "alternateName": "go2padel", "url": DOMAIN + "/",
                           "logo": DOMAIN + ("/img/logo.png" if has_img("logo.png") else "/og.png"),
                           "description": "An independent guide to padel courts and clubs in the UK."}]}, hero, "", True)

    counties = county_towns()
    county_list = '<ul class="rows">' + "".join(
        f'<li><a href="/padel-courts/{region_slug(r)}/"><strong>{e(r)}</strong><small>{plural(len(ts), "town")}, {plural(sum(len(t["venues"]) for t in ts), "venue")}</small>'
        f'<span class="n" aria-hidden="true">{sum(len(t["venues"]) for t in ts)}</span></a></li>' for r, ts in sorted(counties.items())) + "</ul>"
    for r, ts in counties.items():
        cpath = f"/padel-courts/{region_slug(r)}/"
        citems = [("Home", "/"), ("Padel courts", "/padel-courts/"), (r, cpath)]
        nv = sum(len(t["venues"]) for t in ts)
        rows = "".join(f'<tr><th><a href="{venue_path(t, v)}">{e(v["name"])}</a></th><td>{e(t["name"])}</td><td>{e(v["courts"])}</td></tr>'
                       for t in ts for v in t["venues"])
        cbody = (f"<h2>Towns in {e(r)}</h2>" + town_rows(ts, False) +
                 f"<h2>All padel venues in {e(r)}</h2>"
                 f'<div class="tablewrap"><table><thead><tr><th>Venue</th><th>Town</th><th>Courts</th></tr></thead><tbody>{rows}</tbody></table></div>'
                 f'<p class="checked">Details last checked: {CHECKED}. Open a town page for access details and booking links.</p>')
        pages[cpath] = page(cpath, f"Padel Courts in {r}: {nv} Venues in {len(ts)} Towns | {SITE}",
            f"Padel courts and clubs in {r}: {nv} venues across {names([{'name': t['name']} for t in ts])}, with court details and booking links.",
            cbody, {"@context": "https://schema.org", "@graph": [crumb_schema(citems)]},
            band(citems, f"Padel courts in {r}", f"{plural(nv, 'venue')} across {plural(len(ts), 'town')}: {names([{'name': t['name']} for t in ts])}."), "courts")

    items = [("Home", "/"), ("Padel courts", "/padel-courts/")]
    pages["/padel-courts/"] = page("/padel-courts/", f"Padel Courts by Town and County | {SITE}",
        "Browse padel courts by town and county across the North and the Midlands. Each page lists venues, court numbers, access and booking links.",
        town_rows(towns_sorted) + "<h2>Padel courts by county</h2>" + county_list, {"@context": "https://schema.org", "@graph": [crumb_schema(items)]},
        band(items, "Padel courts by town", f"Pick a town to see where you can play. We list {total} venues across {len(TOWNS)} towns and cities, and add more every week."), "courts")

    items = [("Home", "/"), ("Guides", "/guides/")]
    pages["/guides/"] = page("/guides/", f"Padel Guides for Beginners | {SITE}",
        "Plain-English padel guides: what padel is, the rules and scoring, what to bring, choosing a racket and booking a court.",
        guide_rows() + "<h2>Latest from the blog</h2>" + post_rows(sorted(POSTS, key=lambda p: p["date"], reverse=True)[:4]) + '<p class="checked"><a href="/blog/">All blog posts</a></p>',
        {"@context": "https://schema.org", "@graph": [crumb_schema(items)]},
        band(items, "Padel guides", "Short, practical guides for people who are new to padel."), "guides")

    items = [("Home", "/"), ("About", "/about/")]
    pages["/about/"] = page("/about/", f"About {SITE}",
        f"{SITE} is an independent guide to padel courts and clubs in the UK.",
        f"""<article>
<p>We list places to play, town by town, and publish short guides for people who are new to the sport.</p>
<p>We do not run any courts or take bookings. Every venue is operated by its own club or company, and each listing links to that venue's booking or information page.</p>
{pic("logo.png", "go2padel.co.uk logo: a padel ball above the go2padel wordmark", "The go2padel.co.uk logo.", 800, 800, "logo")}
<h2>How we check listings</h2>
<p>Listings are compiled from venue websites, booking platforms, the LTA and local news. Each page shows when it was last checked. Padel is growing quickly, so courts open and details change. Please confirm prices and opening times with the venue.</p>
<h2>Get in touch</h2>
<p>To suggest a venue or correct a listing, email <a href="mailto:{CONTACT}">{CONTACT}</a>.</p>
<h2 id="cookies">Cookies and analytics</h2>
<p>We use Google Analytics to count visits, see which pages are read, how visitors found the site and roughly where they are, at country and city level. Google sets cookies in your browser to do this. We use the figures only as statistics to improve the site, and the advertising features are switched off.</p>
<p>You can opt out at any time with the <a href="/about.html#cookies" data-cookie-settings>cookie settings</a>. If you opt out, the analytics cookies are removed and your visits are no longer counted. Your choice is remembered in your browser.</p>
<p>The domain enquiry form is delivered by Formspree. The details you enter are emailed to us and used only to reply to you.</p></article>""",
        {"@context": "https://schema.org", "@graph": [crumb_schema(items)]},
        band(items, "About this guide", f"{SITE} is an independent guide to padel in the UK."), "about")

    items = [("Home", "/"), ("Domain enquiries", "/domain/")]
    pages["/domain/"] = page("/domain/", f"Domain Enquiries | {SITE}",
        f"Enquire about acquiring the {SITE} domain name.",
        f"""<div class="enquiry">
<div>
<h2>What you get</h2>
<ul>
<li>A short, memorable .co.uk domain name</li>
<li>Transfer completed through an escrow service</li>
<li>A reply usually within two working days</li>
</ul>
</div>
<form class="card-form" action="https://formspree.io/f/{FORMSPREE_ID}" method="POST">
<input type="hidden" name="_subject" value="Domain enquiry: {SITE}">
<p class="hp" aria-hidden="true"><label>Leave this empty <input type="text" name="_gotcha" tabindex="-1" autocomplete="off"></label></p>
<label for="f-name">Your name</label>
<input id="f-name" type="text" name="name" autocomplete="name" required>
<label for="f-email">Email address</label>
<input id="f-email" type="email" name="email" autocomplete="email" inputmode="email" required>
<label for="f-offer">Your offer <span>(optional)</span></label>
<div class="money"><span>£</span><input id="f-offer" type="text" name="offer" inputmode="numeric" placeholder="3,000"></div>
<label for="f-msg">Message</label>
<textarea id="f-msg" name="message" rows="5" required></textarea>
<button type="submit" class="btn">Send enquiry</button>
<p class="small">Your details are used only to reply to this enquiry.</p>
</form>
</div>""",
        {"@context": "https://schema.org", "@graph": [crumb_schema(items)]},
        band(items, "Domain enquiries", f"The owner of {SITE} is open to offers for the domain name."), "domain")

    for t in TOWNS:
        p, h = town_page(t, by_slug)
        pages[p] = h
        for v in t["venues"]:
            p, h = venue_page(t, v, by_slug)
            assert p not in pages, f"duplicate page {p}"
            pages[p] = h
    for g in GUIDES:
        p, h = guide_page(g)
        pages[p] = h
    posts = sorted(POSTS, key=lambda p: p["date"], reverse=True)
    items = [("Home", "/"), ("Blog", "/blog/")]
    pages["/blog/"] = page("/blog/", f"Padel Blog: News and Tips | {SITE}",
        "Padel news, local round-ups and practical tips from go2padel.co.uk.",
        post_rows(posts), {"@context": "https://schema.org", "@graph": [crumb_schema(items)]},
        band(items, "Padel blog", "Local round-ups, news and practical tips for players."), "guides")
    for p_ in posts:
        pth, h = post_page(p_)
        pages[pth] = h
    pages["/404.html"] = page("/404.html", f"Page not found | {SITE}", "Page not found.",
        '<article><p>That page does not exist. Try the <a href="/padel-courts/">court finder</a> or the <a href="/guides/">guides</a>.</p></article>',
        None, band([("Home", "/"), ("Not found", "/404.html")], "Page not found"))

    def flat(path):
        if path.endswith(".html"):
            return path
        parts = path.strip("/").split("/")
        if parts == [""]:
            return "/"
        if parts[0] == "guides" and len(parts) == 2:
            return f"/guide-{parts[1]}.html"
        return "/" + "-".join(parts) + ".html"
    pat = re.compile(r'(?<=")(?:https://go2padel\.co\.uk)?(/(?:[a-z0-9-]+/)+)(?=")')
    def fix(m):
        full = m.group(0)
        return full[: len(full) - len(m.group(1))] + flat(m.group(1))
    pages = {flat(p): pat.sub(fix, h) for p, h in pages.items()}
    out.mkdir(parents=True, exist_ok=True)
    for p, h in pages.items():
        (out / ("index.html" if p == "/" else p.lstrip("/"))).write_text(h, encoding="utf-8")

    here = Path(__file__).resolve().parent
    for f in ("archivo.woff2", "archivo-italic.woff2"):
        (out / f).write_bytes((here / f).read_bytes())
    (out / "favicon.svg").write_text(FAVICON, encoding="utf-8")
    if (here / "og.png").exists():
        (out / "og.png").write_bytes((here / "og.png").read_bytes())
    (out / "site.js").write_text(SITE_JS, encoding="utf-8")
    (out / "style.css").write_text(CSS.strip() + "\n", encoding="utf-8")
    (out / "CNAME").write_text("go2padel.co.uk\n", encoding="utf-8")
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n", encoding="utf-8")
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
    for p in sorted(pages):
        if p != "/404.html":
            imgs = "".join(f"<image:image><image:loc>{DOMAIN}{i}</image:loc></image:image>"
                           for i in dict.fromkeys(re.findall(r'<img src="(/img/[^"]+)"', pages[p])))
            sm.append(f"  <url><loc>{DOMAIN}{p}</loc><lastmod>{CHECKED_ISO}</lastmod>{imgs}</url>")
    sm.append("</urlset>")
    (out / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")
    print(f"Built {len(pages)} pages, {len(TOWNS)} towns, {total} venues -> {out}")

if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "../site")

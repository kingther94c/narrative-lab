"""EXP-0109: do a Level 1 item's facts survive a long document around them? (sub-study S3, Experiment 02).

Design: research/design/substudy_s3_probabilistic_forecasting.md, sections 6.2 (neutral padding,
context length, off-topic sentences) and 6.3, and in section 8 Experiment 02 and "Six more
measurements". EXP-0100 and EXP-0107 found that in short prose neither the layout, nor a cue
declared irrelevant, nor the same cue undeclared moves an answer. By EXP-0107's registered
clause the question of representation moves to long documents. Real text is long: an earnings
release runs to 15,000 tokens. Here the facts of an item stand in about 5,000 tokens of text
about other things, and the probe asks whether the model still finds and uses all of them.

Items. EXP-0100's 24 (its ``probe_items``, draw 20260100), so that its answers to the plain
prose view r2a, every one exact, are the paired base. Same prose (template a), same ask (the
probability alone), same definition, ``--effort medium``.

Padding. For each item, one text of about 20,000 characters in its cover story, written by code
from a bank of sentences kept in this script: 13 sections of everyday matters shared by the
plant, the clinic and the club (canteen, parking, visitors, purchasing, post, ...), four sections
of each of those stories' own, and a bank of its own for Orrin. Sections come in an order drawn
from the item's id, each under its heading, in paragraphs of three to five sentences whose
numbers, dates, times and prices are drawn from the id as well. A document uses a sentence once.
A padding sentence says nothing of the event, of any source of its story or of how reliable
anything is. It holds no percentage, no word the item uses for a report or the event, no word of
frequency, and no name the item uses. ``violations`` checks every sentence against that.

Views. Each is r2a's own paragraphs with padding, the question always last. The three long
views of an item use the same padding in the same order; only where the facts stand differs.

  lb  the facts first, then all the padding
  lm  half the padding, the facts, the other half (split at a section boundary)
  ls  the facts scattered: the setting with the event and the base rate, the process, the common
      cause if there is one, and each source's statement, each a paragraph of its own, spread
      evenly through the padding, which also opens and closes the document
  os  no length: r2a with six sentences of the bank among the statements

The guarantee (section 6.3). A view is a function of the item's id and world. ``read_back`` takes
out every heading and every sentence of the bank, puts the scattered statements back together,
and must be left with EXP-0100's r2a text character for character, which EXP-0100's parser reads
back to the item's facts. It refuses a text with a sentence that is not the bank's.

Two samples of each long view and one of os: 168 calls. Rules, to be fixed in the registry
before the first call. A reply with no readable probability scores 0.5 and is counted. Each view
is compared with EXP-0100's r2a answer to the same item, on the mean absolute log-odds error of
its samples. **Length costs accuracy** when, pooled over the three long views, that paired
difference has a 95% bootstrap interval over items above zero, or when at least 5 of the 144 long
replies are more than 0.02 from the reference. For every reply more than 0.02 off, code says what
it matches within 0.02: the posterior with one statement left out (and, with it, the relays that
pass it on), with one relay counted as a source of its own (named by the source it passes on),
with one report read the other way, with the prior left out, or with every report counted as
independent; "exact" when the match is within rounding (0.002), "no match" otherwise. Where a statement was left out, its place in the
document is recorded.

The first 8 calls (every view on the first item of F2 and of F3) are read for form only; the
texts stand if at least 7 have a readable probability.

    conda run --no-capture-output -n nlab python research/experiments/exp0109_s3a_long_v0.py selftest
    conda run --no-capture-output -n nlab python research/experiments/exp0109_s3a_long_v0.py show --id F2 --view ls
    conda run --no-capture-output -n nlab python research/experiments/exp0109_s3a_long_v0.py prepare [--dry]
    conda run --no-capture-output -n nlab python research/experiments/exp0109_s3a_long_v0.py run --check
    conda run --no-capture-output -n nlab python research/experiments/exp0109_s3a_long_v0.py formcheck
    conda run --no-capture-output -n nlab python research/experiments/exp0109_s3a_long_v0.py run
    conda run --no-capture-output -n nlab python research/experiments/exp0109_s3a_long_v0.py score
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import functools
import hashlib
import json
import re
import sys
import threading
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp0100_s3a_views_v0 as v1  # noqa: E402  (the items, r2a, the parser, the base replies)

e83, env, ren, sc, e23 = v1.e83, v1.env, v1.ren, v1.sc, v1.e23
VERSION = "long-v0"
OUT = env.DRIVE / "s3" / "exp0109"
RUN = "exp0109_long"
EFFORT = "medium"
LONG = ("lb", "lm", "ls")
VIEWS = (*LONG, "os")
SAMPLES = {"lb": (1, 2), "lm": (1, 2), "ls": (1, 2), "os": (1,)}
TARGET = 20000                  # characters of padding in a long view
OFF_TOPIC = 6                   # bank sentences in os
TOL, WIDE = v1.TOL, v1.WIDE     # log-odds: an answer is off; the wider bound beside it
EXACT = 0.002                   # log-odds: a match within the rounding of a four-decimal answer
LONG_OFF = 5                    # of the 144 long replies, for the rule
CHECK_MIN = 7

# ---------------------------------------------------------------- the bank
# Slots: <12-60> a whole number, <$300-1900> a price, <day>, <days> (two), <date>, <time>, <month>, <nth>.

SHARED = {
    "Canteen": [
        "The canteen opened at <time> on <day> and stayed open half an hour longer than it had the week before.",
        "A new lunch menu began on <date>, with <3-6> hot dishes and a long table of salads by the window.",
        "The kitchen bought <40-90> kilos of potatoes and <12-30> kilos of onions at the market on <day>.",
        "Soup was sold at <2-5> dollars a bowl, and bread was put out beside it at no charge.",
        "The coffee machine by the stairs was replaced with one that takes cards as well as coins.",
        "<18-45> people asked for a dish without meat on <day>, and the cook made a second tray of lentils.",
        "The chairs in the dining room were covered again in green cloth, which took <3-9> days from start to finish.",
        "The cook asked that trays be stacked by the door and not left on the tables after lunch.",
        "The canteen ran out of oranges on <day> and put out apples and a bowl of nuts instead.",
        "Breakfast was served from <time> for anyone who had put their name down the evening before.",
        "Tea was moved to the long table near the window so that the queue no longer blocked the door.",
        "The kitchen's order for flour came to <$180-460> dollars and was paid on <date>.",
        "A card on the counter asked people to bring their own mugs, and <20-60> did so on the first day.",
        "The dishwasher was set to a shorter cycle, and the cook said the glasses came out cleaner for it.",
        "Bread left over on <day> was taken to a hostel in town, as it has been since <month>.",
        "The cook tried a new recipe for bean stew on <day> and served <25-70> bowls of it before two o'clock.",
    ],
    "Parking and grounds": [
        "There were <40-120> cars in the yard at <time> on <day>, and a few more had parked on the grass verge.",
        "The barrier at the main gate was moved two metres back so that lorries can turn without touching the kerb.",
        "Bicycles may now be left in the covered rack behind the east wall, which has room for <20-48>.",
        "The hedge along the road was cut on <date>, and the clippings went away in <2-6> loads.",
        "The bays nearest the door are kept for visitors until <time> each day, and a small sign says so.",
        "A hollow by the steps that holds water after rain was filled with gravel on <day>.",
        "<6-20> permits were given out for the rear car park, and two were handed back unused.",
        "The gate to the lane behind the building now opens at <time> instead of half past seven.",
        "New white markings were painted in the yard over two evenings, at a cost of <$300-900> dollars.",
        "Leaves were swept from the paths on <days> and piled by the compost heap behind the sheds.",
        "A row of <8-24> shrubs was put in beside the main entrance in <month>, and a hose was run out to them.",
        "The bench under the oak was given a fresh coat of varnish and stood to dry for two days.",
        "Delivery vans were asked to wait by the north wall and not in front of the steps.",
        "A skip was hired for <3-9> days to clear old furniture from the sheds, for <$120-380> dollars.",
        "Snow had been cleared from the paths by <time> on <date>, and grit was put down on the ramp.",
        "Spaces for motorcycles went up from <2-4> to <5-9> once the old bins were moved round the corner.",
    ],
    "Visitors and reception": [
        "<12-60> visitors signed in at reception on <day>, the most on any day since <month>.",
        "Visitor badges are now blue, and the old yellow ones were collected and sent for recycling.",
        "A group of <8-22> students came on <date> and were shown round the building for an hour and a half.",
        "The reception desk was moved to the left of the door, where the light is better in the afternoon.",
        "Umbrellas left at reception for more than a month are given to the charity shop on the corner.",
        "The visitors' book was full by <date>, and a new one with ruled pages was bought for <8-25> dollars.",
        "A party of <4-9> people from the town hall came at <time> and stayed for lunch.",
        "The bell at the front door was changed for a quieter one, after a neighbour asked about it.",
        "Reception took in <3-14> parcels on <day>, one of them meant for the house next door.",
        "Chairs for <10-24> were put out in the hall on <day>, and they were all taken by <time>.",
        "A family came back to collect a coat that had been left on a hook on <date>.",
        "The brass letters over the front door were cleaned, and one that had fallen off was put back.",
        "Two schools wrote to ask for a visit, and dates in <month> were offered to both.",
        "The reception phone was answered by a second person at lunchtime from <date>.",
        "A sign for the taxi rank was put up at the corner, so that visitors no longer wait in the road.",
    ],
    "Telephones and computers": [
        "The office computers were restarted overnight on <day> so that an update could be put on them.",
        "<3-12> laptops were bought for <$1800-5200> dollars, and the old ones went for recycling.",
        "The telephone number for bookings changed on <date>, and callers to the old one hear the new one.",
        "Staff were asked to choose new passwords of at least <10-14> characters by <date>.",
        "The printer on the second floor now prints on both faces of the paper unless it is told otherwise.",
        "A shared calendar for the meeting rooms was started in <month>, and <14-40> people use it.",
        "The page of the website with the opening hours was written again, and a map was added to it.",
        "Mobile phones work better in the basement since a small aerial was put on the roof.",
        "The screen in the lobby shows the day's events and the times of the buses into town.",
        "The internet came from a second provider for <2-6> hours on <day> while cables were laid in the street.",
        "A copy of the office files is now kept in a second building across the road.",
        "The photocopier asked for toner on <day>, and <2-5> cartridges were put in the cupboard beside it.",
        "The answerphone is emptied at <time> each evening, and urgent messages are passed on by hand.",
        "<5-18> old keyboards went to a school that had asked for them in <month>.",
        "The code for the back door was changed on <date>, and the new one is with reception.",
    ],
    "Purchasing": [
        "<6-30> boxes of printer paper came on <day> for <$90-420> dollars, stacked in the corridor by noon.",
        "The cheapest of three quotes for new blinds was <$600-1900> dollars, and it was taken.",
        "A standing order for light bulbs was cut from every month to every <2-4> months.",
        "<2-9> stepladders were bought, since the old ones did not reach the new shelves.",
        "The stationery cupboard was filled again with pens, tape, staples and <10-40> notebooks.",
        "Postage for the quarter came to <$240-880> dollars, a little less than in the spring.",
        "A supplier in the next town sent samples of carpet in <4-9> shades of grey.",
        "The bill for the new curtains was paid on <date>, after <30-90> dollars were taken off it.",
        "<20-60> mugs with the new logo were ordered at <3-6> dollars each, half of them in white.",
        "The contract for window cleaning was renewed for another <2-4> years on the same terms.",
        "A catalogue of office chairs went round, and <8-20> people marked the one they liked best.",
        "Cardboard boxes are now kept for packing and not thrown away, which saved about <$60-240> dollars.",
        "The budget for small purchases is <$400-1500> dollars a month, and anything over it needs a signature.",
        "Two old filing cabinets were sold to a furniture dealer for <20-70> dollars each.",
        "Paint for the corridor was chosen from <3-7> samples, and a pale blue got the most marks.",
        "Batteries were bought in packs of <12-48>, which last the building about a year.",
    ],
    "Cleaning and waste": [
        "The windows were washed inside and out on <days>, and the frames were wiped down as well.",
        "<3-9> bins for paper were added on the upper floor, each with a lid and a blue label.",
        "The carpets were shampooed overnight on <day>, and the rooms smelled of lemon the next morning.",
        "Glass is now collected on the first <day> of each month, from the yard behind the kitchen.",
        "A new cleaner began on <date> and works from <time> until lunchtime.",
        "The mop cupboard was cleared out, and <2-5> bags of old rags were thrown away.",
        "Food waste goes into the brown bins, which are emptied every <2-4> days.",
        "The lift floor was laid again with a darker rubber that hides scuffs.",
        "Paper towels in the washrooms were changed for driers, which the cleaners say leave less mess.",
        "Cobwebs in the stairwell were cleared with a brush on a pole <3-5> metres long.",
        "The cleaning firm's bill for <month> was <$500-1400> dollars, paid within the fortnight.",
        "Spare light bulbs and <10-30> old magazines were found behind the radiator in the store room.",
        "The bins are now put out on <day> evenings, because the lorry comes earlier than it did.",
        "A spill of blackcurrant juice on the stairs was cleaned up within the hour.",
        "The floor by the entrance is mopped twice on wet days, and a mat was bought for the steps.",
    ],
    "Meetings and calendar": [
        "The monthly meeting was held on <date> and lasted <45-110> minutes, with a break for tea.",
        "<6-16> people came to the meeting on <day>, and two more joined by telephone.",
        "The holiday dates were agreed, and the office closes on <date> for <3-5> days.",
        "The agenda was sent round on <day>, together with the minutes of the last meeting.",
        "A plan to begin meetings at <time> instead of nine was put off until <month>.",
        "The long-service awards will be given on <date>, and <4-11> people will get one.",
        "The meeting room on the ground floor was in use on <12-20> days in <month>.",
        "A birthday was marked with cake at the end of the meeting on <day>.",
        "The group for the summer fair met for the first time and chose a date in <month>.",
        "The minutes are now typed up the same day and sent round by <time>.",
        "The clock in the meeting room was <4-9> minutes slow and was set again by the caretaker.",
        "A walk for charity on <date> raised <$350-1900> dollars for the town library.",
        "Two meetings on <day> clashed, so one of them moved to the library.",
        "The staff photograph was put off until <date>, because the photographer was away.",
        "The calendar for next year went on sale for <6-15> dollars, with a picture for each month.",
    ],
    "Notices": [
        "A brown glove and a child's scarf are waiting in the box by reception.",
        "The collection for the food bank takes tins and packets until <date>.",
        "A choir is looking for altos and meets on <day> at <time> in the back room.",
        "Someone left a cake on the shelf in the second-floor kitchen, with no name on it.",
        "Old books can be swapped on the shelf by the stairs, which now holds more than <60-140>.",
        "The first-aid course on <date> still has <3-9> places, and tea is provided.",
        "The yoga class moves to <day> evenings from <month>, in the same room as before.",
        "A lift to work is offered from the north of town, leaving at <time> each morning.",
        "A notice by the door asks everyone to close the windows before they go home.",
        "The fern on the landing is watered on <days>, and nobody else need do it.",
        "The wall map of the region was moved to the corridor, where more people can see it.",
        "Someone left a tray of shortbread in the kitchen on <day>, and it was gone by <time>.",
        "The lending shelf of tools now has a drill and <2-6> sets of screwdrivers.",
        "The bus stop outside moved <30-90> metres down the road from <date>.",
        "An evening class in watercolours starts in <month>, with room for <6-14>.",
    ],
    "Staff library": [
        "The staff library took in <20-70> books from a house clearance, and a volunteer is putting them in order.",
        "Books borrowed before <month> are due back by <date>, and a small charge is made after that.",
        "The atlas that went missing in <month> turned up behind a radiator on <day>.",
        "The library desk was moved under the window, and a lamp with a green shade was bought for it.",
        "A shelf of books about mountains was lent to the hostel down the road for the summer.",
        "The library stays open until the last person leaves, which on <day> was after nine o'clock.",
        "Children's stories are kept on the lowest shelf, and several were mended with tape in <month>.",
        "Someone asked for more books on gardening, and <4-12> were ordered on <date>.",
        "The card catalogue was typed out by two retired teachers, who found <6-30> books nobody knew about.",
    ],
    "Trips and outings": [
        "A coach for <30-52> people was booked for the trip to the coast on <date>, leaving at <time>.",
        "Lunch on the trip is not included, and the café by the pier closes at four.",
        "The last trip, to a museum of clocks, cost <12-40> dollars a head and came home an hour late.",
        "The outings group meets on <day> to choose between a castle and a garden of rare trees.",
        "Seats on the coach are given out in the order people sign up, and <18-40> have signed so far.",
        "The picnic in <month> moved to the park because the path by the river was under water.",
        "Photographs from the trip are pinned up outside the canteen until the end of <month>.",
        "The driver asked everyone to be back at the coach by <time>, and everyone was.",
    ],
    "Garden": [
        "The vegetable beds behind the building gave <10-40> kilos of beans in <month>, which went to the kitchen.",
        "The water butt was moved nearer the shed so that the hose reaches the far beds.",
        "<8-20> people signed up to look after the beds, each for a fortnight at a time.",
        "The roses by the gate were pruned in <month> and given a new trellis of pale wood.",
        "A robin nested in the watering can, so the can was left on its hook until the chicks had flown.",
        "The compost is turned on the first <day> of the month, and a fork is kept by the heap for it.",
        "The herb bed now has thyme, sage and <3-7> kinds of mint.",
        "The bench by the pond was mended by a retired joiner who lives next door.",
    ],
    "Finance": [
        "The accounts for the quarter were closed on <date>, a day earlier than the quarter before.",
        "The bank changed the card for the petty cash, and the new one needs a code of four digits.",
        "Train fares came to <$500-2400> dollars in <month>, most of them for one conference.",
        "A refund of <40-180> dollars came back from the phone company for a number that had been cut off.",
        "The insurance was renewed on <date> at the same price as the year before.",
        "An auditor spent two days in the small office and asked mostly about stamps.",
        "The petty cash tin held <60-240> dollars on <day>, after the milk had been paid for.",
        "Invoices are now filed by supplier instead of by date, which the bookkeeper says is quicker.",
    ],
    "Volunteers": [
        "<10-34> volunteers came to the open morning on <date>, and most of them signed up on the spot.",
        "The volunteers' coffee morning moved to the first <day> of the month, at <time>.",
        "A volunteer who has helped for <10-30> years was given a clock at the summer party.",
        "Volunteers are asked to wear the green badge, which hangs on the hooks by the lift.",
        "Someone offered to run a book club, and <6-16> names were on the paper by the evening.",
        "The volunteers' rota is written up in the back office, in three colours.",
        "A volunteer from the music school gives a short concert in the lobby on <day> afternoons.",
        "Two volunteers painted the garden gate in a single afternoon, and it had dried by supper.",
        "The volunteers raised <$240-1100> dollars with a stall of jams and second-hand toys.",
        "A thank-you card for the volunteers was signed by everyone on the second floor.",
        "New volunteers spend their first <2-5> mornings with someone who has done the work before.",
        "The volunteers' kitchen was given a second fridge, which is kept for milk and cheese.",
    ],
    "Neighbours": [
        "The neighbours on the corner asked whether the hedge could be kept lower, and it was cut on <date>.",
        "A street party is planned for <date>, and the road will be closed from <time>.",
        "The baker next door brings bread at <time>, and the smell of it reaches the stairs.",
        "The school down the road borrowed <10-40> folding chairs for its summer concert.",
        "A cat from the house opposite sleeps on the warm step by the back door, and nobody minds.",
        "The neighbours' building work will go on for <4-12> weeks, and the lorries come before <time>.",
        "A new café opened on the corner in <month>, and its soup is said to be very good.",
        "The florist on the corner sells cut flowers at half price after <time>.",
        "The street lamp outside was changed for a brighter one, and the neighbours asked for a shade on it.",
        "A marching band practised in the park on <day> evenings until the end of <month>.",
        "The neighbours' dog was found in the yard on <date> and was taken home by the postman.",
        "The pavement in front of the building was laid again, in <3-6> sections, one each morning.",
    ],
    "Post and parcels": [
        "The post came at <time> on <day>, nearly an hour later than the week before.",
        "A parcel the size of a wardrobe held <4-10> lampshades and a great deal of paper.",
        "Letters for people who have left are kept for a month and then sent back.",
        "A card was left on the mat on <day>, because nobody had heard the bell.",
        "The franking machine was changed, and the old one was sold to a stamp collector.",
        "The post room has a small scale that weighs up to <5-30> kilos, and it is kept by the window.",
        "<15-60> Christmas cards were kept for next year's craft table.",
    ],
}

OWN = {
    "sensors": {
        "Stores": [
            "The stores took in <200-900> bolts in <3-6> sizes on <day>, in wooden crates.",
            "Gloves are on the second shelf from the top, in sizes from small to extra large.",
            "<6-20> drums of cleaning fluid were moved to the lower rack so that they can be lifted by hand.",
            "The stocktake on <date> found <2-9> more boxes of washers than the books showed.",
            "A new label printer puts the date and the shelf number on every box.",
            "Overalls are handed out on <day> mornings, and worn ones are taken in exchange.",
            "The stores door is locked at <time>, and the key hangs in the office.",
            "<12-40> pairs of boots were ordered, after the last lot turned out a size too narrow.",
            "Offcuts of timber are set aside for the joiner, who makes crates from them.",
            "A pallet of paint came <2-5> days early and stood in the corridor overnight.",
            "The ladder racks were painted yellow so that nobody walks into them in the dark.",
            "Returned packaging earned a credit of <$80-320> dollars in <month>.",
            "The weighing scale in the stores was moved nearer the door.",
            "Spare shelving from the old office was put up along the back wall of the stores.",
        ],
        "Goods in": [
            "<4-14> lorries were unloaded on <day>, the first of them before <time>.",
            "A shipment of steel rod was held at the port for <2-6> days and came in on <date>.",
            "The forklift driver asked for a second mirror on the loading bay, and one was put up.",
            "Deliveries from the north now come by the ring road, which adds about <10-35> minutes.",
            "A crate of <60-240> light fittings was signed for on <date>.",
            "The loading bay was marked out again with white paint.",
            "Drivers are asked to switch off their engines while they wait.",
            "The weighbridge gave out <30-110> tickets in the first half of <month>.",
            "Two vans met in the narrow lane by the gate, and one of them backed up to the road.",
            "A load of sand for the paths was tipped by the north fence on <day>.",
            "The carrier changed its collection from <time> to the early afternoon.",
            "A box of catalogues meant for another site was sent on the same day.",
            "<15-60> pallets were stacked two high to make room for the new racking.",
            "The haulier's bill for <month> was <$700-3200> dollars.",
        ],
        "Buildings": [
            "Moss was cleared from the workshop roof, and two slates were put back.",
            "The heating came on at <time> in the offices and an hour later in the workshop.",
            "The radiators on the upper floor were turned up, and the rooms were warm by the afternoon.",
            "The stairs at the back were painted grey with a yellow edge.",
            "A window that would not shut was planed down by the joiner.",
            "A shelf for helmets was put up by the east door, with <10-24> hooks under it.",
            "The floor in the packing hall was sanded and varnished over <3-6> nights.",
            "The lift to the third floor was out of use for <2-5> hours on <day> while its lights were changed.",
            "The doors of the packing hall were widened by <20-60> centimetres.",
            "The next fire drill is on <date> at <time>, and everyone leaves by the yard.",
            "The workshop clock was put on summer time on <date>.",
            "A row of lockers was moved so that the washroom door opens all the way.",
            "The railings along the steps were scraped and painted dark green.",
            "Two of the skylights were cleaned from the outside, and the hall is brighter for it.",
        ],
        "Staff rota": [
            "The rota for <month> was pinned up by the kitchen on <date>.",
            "<3-9> people swapped days with one another, and the office was told in writing.",
            "The night team had <6-14> people on it, one more than the month before.",
            "Lunch is now taken in two halves, the first at <time>.",
            "A new apprentice started on <date> and is with the joiner for the first month.",
            "The canteen manager is away from <date> for <5-12> days, and the deputy cook stands in.",
            "Requests for holiday in <month> closed on <date>, and there were <10-34>.",
            "An extra cleaner was taken on for the two evenings when the floors are washed.",
            "Overtime in <month> came to <40-180> hours, most of it in the packing hall.",
            "<2-7> people have offered to work on the public holiday.",
            "The shift leaders met on <day> to agree the dates for the summer.",
            "A first-aider is named for each day, and the names are on the wall by the kitchen.",
        ],
    },
    "screening": {
        "Waiting area": [
            "<12-30> chairs were set out in the waiting area, and four of them have arms.",
            "The toy box was emptied, washed and filled again on <date>.",
            "The old magazines were thrown out, and <8-20> new ones were put on the low table.",
            "A tank with <5-14> small fish stands by the window, and children like to sit near it.",
            "The music in the waiting area was turned down after several people asked for it.",
            "The water cooler was moved out of the sun, next to the coat stand.",
            "The television in the corner shows a channel about gardens with the sound off.",
            "A second clock was hung over the door, because the first could not be seen from the back row.",
            "The children's corner was given a low table and <4-9> small stools.",
            "Everything older than <month> was taken down from the board by the door.",
            "A coat stand was bought for <20-70> dollars and stands by the radiator.",
            "The chairs nearest the door were turned to face the window.",
            "A box of chocolates for the staff was left at the desk on <day>.",
        ],
        "Supplies": [
            "<10-40> boxes of gloves came on <day>, in two sizes, and were carried up by hand.",
            "The order for tissues was doubled from <month>, since the old one lasted only <9-16> days.",
            "Paper cups are now bought in sleeves of <50-100>, which fit the holder by the cooler.",
            "The store cupboard was put in order by use instead of by size.",
            "Hand soap was changed to one without scent, at the staff's request.",
            "<3-8> trolleys had new wheels put on them, and they no longer squeak.",
            "The linen is collected on <days> and comes back the next morning.",
            "A pallet of paper towels filled half the corridor until it was carried upstairs.",
            "Aprons are kept in the drawer under the sink, white ones to the left and blue ones in the middle.",
            "The price of cotton went up by <4-20> dollars a box in <month>.",
            "The spare keys are kept in a small tin in the office.",
            "Stamps were bought in rolls of <100-500>, which is cheaper than buying them singly.",
            "The shelf for blankets was lowered so that they can be reached without a step.",
        ],
        "Staffing": [
            "A new receptionist began on <date> and sat with the others for the first <3-8> days.",
            "Since <month> there are <2-4> people at the desk before <time>.",
            "The office manager is away from <date> for <5-14> days.",
            "Lunch for the staff is brought in on <day> and paid for from the tea fund.",
            "The name badges were changed for ones with larger letters.",
            "<3-10> members of staff asked to work from home on <day>.",
            "The staff dinner is booked for <date>, with places for <18-60>.",
            "A card for the cleaner, who is retiring, went round and was signed by <14-40> people.",
            "The pay date moved to <date> because of the holiday.",
            "New uniforms were ordered in navy, and the old green ones are to be handed in.",
            "Two people have learned sign language and wear a blue badge to show it.",
            "The staff kitchen has a new kettle, bought with <20-60> dollars from the tea fund.",
        ],
        "Building": [
            "The corridor on the ground floor was painted pale yellow over <2-4> nights.",
            "The lift was serviced on <date>, and its buttons now light up.",
            "The heating was turned on from <time>, after the first cold morning of the year.",
            "A handrail was added to the ramp, which is <4-9> metres long.",
            "The blinds in the small rooms were taken down, washed and put back.",
            "A drop of oil stopped the squeak in the door of the small office.",
            "The basement was cleared of old chairs, which went to a youth club.",
            "The path to the back door was laid again with flat stones.",
            "A new carpet was put down in the office, and the desks went back a little nearer the window.",
            "The skylight over the stairs was cleaned, and the landing is much lighter.",
            "The boiler room was painted, and the pipes were labelled in two colours.",
            "A bookcase for the children's corner was made by the caretaker and filled with <20-60> books.",
        ],
    },
    "league": {
        "Ticket office": [
            "The ticket office opened at <time> and had sold <300-1900> tickets by lunchtime.",
            "Season ticket holders can now collect their cards from the window nearest the bus stop.",
            "The price of a child's ticket stays at <5-12> dollars for the rest of the year.",
            "A second window was opened on <day>, because the queue had reached the road.",
            "<20-80> tickets were handed back and sold again within the hour.",
            "Tickets are sent by post until <date>, and after that only by email.",
            "The sellers at the gates were given new bags with a wide strap.",
            "The ticket printer was changed for a quieter one, which prints in blue.",
            "Groups of more than <10-25> get a free seat for their driver.",
            "The phone in the ticket office rang <120-480> times on <day>.",
            "Seats in the stand by the river were the first to go.",
            "A card in the window asks people to have their money ready.",
        ],
        "Club shop": [
            "The club shop sold <40-220> scarves on <day>, more than hats for the first time.",
            "New mugs with the club crest came in, at <6-14> dollars each.",
            "The shop opens at <time> on weekdays and closes for an hour at lunch.",
            "A chart of children's shirt sizes was put up by the till.",
            "Last year's shirts are sold at <8-20> dollars to make room for the new ones.",
            "The shop took <$2400-9800> dollars in <month>, most of it in the last week.",
            "A box of key rings was found behind the counter and put on sale.",
            "The shop window was filled with photographs of the ground from <30-70> years ago.",
            "Knitted hats in the club colours are made by a group that meets on <day>.",
            "The till was moved so that people can pay without blocking the door.",
            "A customer asked for a scarf two metres longer than any in the shop.",
        ],
        "Ground and stands": [
            "<120-400> seats in the east stand were given new numbers, painted in white.",
            "The steps of the west stand were painted with a yellow edge.",
            "The gutter on the north stand was replaced over <3-8> days.",
            "The railings by the main gate were painted in the club colours.",
            "The loudspeakers in the far corner were turned, and they can now be heard from the street.",
            "The floodlights were washed, which took a crane and <2-4> people.",
            "The drinking fountain by the turnstiles was moved <5-20> metres, nearer the exit.",
            "A place for prams was marked out by the south gate.",
            "The clock on the main stand was painted again in white and gold.",
            "A new flagpole, <8-14> metres tall, was put up behind the west stand.",
            "Litter from the stands filled <20-60> sacks on <date>.",
        ],
        "Hospitality": [
            "The lounge served <60-260> lunches on <date>, and the last table left after four.",
            "The lounge menu has <3-6> starters and a cheese board with a jar of honey.",
            "A guest speaker came on <day> and stayed for coffee.",
            "The lounge carpet was cleaned overnight and was dry by <time>.",
            "<10-30> tables were set with blue cloths and white candles.",
            "The chef asked for a second oven, and one is to be put in during <month>.",
            "Every table in the lounge is booked for <month>, with <4-12> more waiting.",
            "The lounge windows look over the car park, where the trees were pruned.",
            "A birthday party for <20-60> people was held in the lounge on <day>.",
            "The bar in the lounge takes cards only from <date>.",
            "A piano was tuned for the party and will stay in the lounge.",
        ],
    },
    "orrin": {
        "The markets": [
            "Barley sold at <3-7> crowns a measure in the morning and a crown less by evening.",
            "A new stall of painted bowls opened by the fountain and sold <20-60> bowls on its first day.",
            "Salted cheese from the hill farms came in <6-14> carts, and the last of it was gone before noon.",
            "The stallholders agreed to keep the middle row clear so that carts can turn.",
            "A seller of ribbons moved to the north row, where there is more shade in the afternoon.",
            "Candles went up by a crown a dozen, because the bees had done poorly in the spring.",
            "The market opened an hour early on the <nth>, since the feast fell on the day after.",
            "Copper pans were sold by weight, and the largest of them came to <18-40> crowns.",
            "<3-8> acrobats performed by the wells and sent a hat round when they had finished.",
            "A stall that sells nothing but buttons has <90-240> kinds, and children like to sort them.",
            "Apples were plentiful, and a basket of <30-60> cost no more than two crowns.",
            "The old scales were replaced by ones with brass pans, which are easier to see in the dusk.",
            "A traveller sold maps of the northern valleys, drawn in blue and brown ink.",
            "The market cats were given a dish of milk by the fish stalls, as is the custom there.",
            "Onions came in plaits of <20-40>, and the longest plait was hung over the gate.",
        ],
        "Bread and fish": [
            "The bakers lit their ovens at <time> on the <nth>, so that the loaves were ready for the feast.",
            "A loaf of dark bread costs <2-5> crowns, and a loaf with seeds costs a crown more.",
            "The catch on the <nth> was mostly herring, and <12-40> barrels were salted by nightfall.",
            "Smoked eels were hung in the long shed, and their smell reached the upper streets.",
            "A baker's boy dropped a tray of rolls by the steps, and the pigeons had them in a moment.",
            "The new oven by the east gate bakes <60-200> loaves at a time.",
            "Mussels are left alone in the warm months, and the pots are mended while they wait.",
            "Flour from the north came <2-6> days late, because a bridge was being rebuilt.",
            "The cook at the inn by the square makes a pie with <5-12> sorts of fish in it.",
            "The fishwives sang while they cleaned the catch, and people stopped to listen.",
            "Salt was sold in blocks the size of a brick, at <6-14> crowns each.",
            "The fish stalls close at noon, and what is left goes to the almshouse.",
            "Honey cakes were sold on strings, <6-12> to a string, and the strings were reused as kite tails.",
        ],
        "The docks": [
            "<4-14> ships came in on the <nth>, two of them with timber from the south.",
            "A crane on the long quay lifted a bronze bell that weighed as much as <6-20> men.",
            "The rope walk made <200-700> fathoms of new rope, most of it for the fishing fleet.",
            "A ship painted green from stem to stern tied up at the far end, and people came to look at it.",
            "Sailors may now sleep in the upper room of the rope walk for <2-5> crowns a night.",
            "The lamp at the end of the mole was lit at dusk and burned until the last boat was in.",
            "Cargo is weighed on the great scale by the steps, which needs <3-5> people to move it.",
            "A parrot got loose from a ship and sat on the customs house for most of the day.",
            "Barrels of oranges were opened on the quay, and anyone could buy one orange for a crown.",
            "The old anchor by the steps was painted black and is used as a bench.",
            "Nets are dried on the south wall, and by noon the whole wall is covered in them.",
            "A boat race for children was held between the two stone piers, and every boat came home.",
        ],
        "Roads and bridges": [
            "The stone bridge by the tannery was swept, and moss was scraped from its steps.",
            "A new milestone was set on the hill road, <3-9> miles from the east gate.",
            "The ferry costs one crown for a person and two for a cart, and dogs go free.",
            "The paving in the lower square was taken up and laid again, with <400-1600> new stones.",
            "Carts keep to the left on the hill road, and a painted stone at the top reminds them.",
            "A footbridge of rope was hung across the gorge for the harvest, and it sways in the wind.",
            "The lamps on the river steps were filled with a cheaper oil that smokes a little.",
            "Snow closed the north road on the <nth>, and it was open again four days later.",
            "A cart lost a wheel on the bridge, and the queue behind it reached the baker's.",
            "The signposts on the hill road were painted white with blue letters at every crossing.",
            "The path by the millstream was widened so that two people can walk side by side.",
        ],
        "Gardens and fields": [
            "The plum trees by the east wall flowered early, and people came to sit under them.",
            "Barley was sown in the long field on the <nth>, and the rooks had to be chased off it.",
            "The gardeners dug <6-20> new beds behind the baths and filled them with lavender.",
            "A beehive was moved to the field by the south gate, where the clover grows.",
            "The harvest of beans filled <30-90> sacks, and the sacks filled the barn.",
            "Sheep were brought down from the hills on the <nth>, a flock of <80-300>.",
            "A scarecrow in a blue coat stands in the long field and is said to look like the innkeeper.",
            "Pears were picked by hand and laid in straw, so that they will last until the feast.",
            "The glasshouse on the hill grows peppers, and a few were sold at <4-9> crowns each.",
            "Rain came at last on the <nth>, and the lower fields were under water for a day.",
            "The school planted <30-90> saplings along the hill road, each with a child's name on a tag.",
            "Goats got into the herb garden and ate most of the parsley and all of the mint.",
        ],
        "Feasts and music": [
            "The feast of lamps falls on the <nth>, and the streets will be lit from dusk.",
            "A band of <5-12> players came from over the hills with drums and a long horn.",
            "The choir learned a new song for the feast, which has <4-9> verses and a loud ending.",
            "Masks were painted for the parade, and the largest was a fish with a mouth that opens.",
            "The dancing went on until the lamps burned down, and the last to leave was the cook.",
            "Fireworks were brought by cart and kept in the stone cellar, away from the kitchens.",
            "A storyteller sat by the well for three evenings and told one story in three parts.",
            "The feast tables were set end to end down the whole length of the long street.",
            "Drums for the children were made from old barrels, and <20-60> were ready in time.",
            "A puppet theatre gave a play about a clever goat, and the goat had the last word.",
            "The bells rang at noon on the feast day, and then the whole city was quiet for a minute.",
            "A lute with a cracked back was mended and played at the wedding on the <nth>.",
        ],
        "The baths": [
            "The baths opened again after their floors were tiled in blue, with <2000-9000> tiles.",
            "The hot pool is heated from dawn, and by noon the steam reaches the street.",
            "Towels are lent at the door for a crown, though most people bring their own.",
            "A new rule asks bathers to leave their sandals by the steps.",
            "The cold pool was drained and scrubbed on the <nth>, and <3-9> rings were found at the bottom.",
            "Soap made with lavender is sold at the baths, at <3-8> crowns a cake.",
            "The attendants wear yellow, so that they can be found in the steam.",
            "The baths close at <time>, except on the evening before a feast.",
            "A bench of warm stone was built along the east wall, and it fills up early.",
            "The pipes from the hill spring were cleared, and the water is colder than it was.",
        ],
        "Schools": [
            "The school by the north gate took in <12-40> new children on the <nth>.",
            "Lessons in drawing maps are given twice a week by a retired sailor.",
            "Each child brings a candle in the dark months, and the room smells of wax.",
            "The school garden grew <5-15> pumpkins, and the biggest was carried in the parade.",
            "A clock made of wood was given to the school, and it strikes every quarter of an hour.",
            "The older children taught the younger ones to whistle, to the teacher's regret.",
            "Ink is mixed on the first day of the month, and half of it ends up on sleeves.",
            "The teacher's dog comes to lessons and sleeps under the window.",
            "A play about the founding of the city was put on by the youngest children.",
            "Paper boats were floated down the millstream, and <14-50> reached the bridge.",
        ],
        "Crafts": [
            "The potters fired <60-240> bowls on the <nth>, and the kiln was still warm two days later.",
            "A shoemaker by the east gate sells boots with a copper heel, at <20-60> crowns a pair.",
            "The dyers hung cloth over the lane, and people walk under red and green stripes.",
            "A carver made a chair from a single log, which took <3-9> weeks.",
            "Baskets from the reed beds are sold in sizes that fit inside one another.",
            "The smith hung a row of <10-30> horseshoes over his door, the first of them his grandfather's.",
            "A tailor cut a coat from a sail, and it keeps out the rain.",
            "The coloured glass over the chapel door was cleaned by a man on a very tall ladder.",
            "Saddles are made in the yard behind the inn, and the smell of leather reaches the square.",
            "The cooper bent <20-60> staves over steam and had a barrel by nightfall.",
            "A rope of silk for the feast was twisted by <6-14> people walking backwards.",
            "The paper mill by the stream makes a sheet that is almost blue.",
        ],
        "Lodgings": [
            "The inn by the square has <8-24> rooms and a cat that goes where it likes.",
            "A bed for the night costs <3-9> crowns, with bread in the morning.",
            "Travellers from the hill towns filled the inns before the feast, and some slept in the hay loft.",
            "The innkeeper put a map of the city on the wall, with the baths marked in red.",
            "The rooms on the upper floor of the inn now have glass in every window.",
            "A merchant left a trunk at the inn and has not come back for it.",
            "Hot water is carried up to the rooms at <time>, in copper jugs.",
            "The inn's dining room was painted with a frieze of dolphins.",
            "A lodger plays the flute at night, and the others have asked him to stop at <time>.",
            "The stables behind the inn hold <12-40> horses and, in winter, two donkeys.",
            "The inn on the hill road serves a soup of chestnuts that people walk a long way for.",
        ],
        "Birds and beasts": [
            "Storks came back to the chimney of the old tannery on the <nth>, as they do each year.",
            "A fox was seen on the hill road at dusk, and it did not run away.",
            "The city's horses are washed in the river on the first evening of the month.",
            "<40-150> geese were driven to market along the river path, with a boy at the back.",
            "A stray dog has taken to the men who light the lamps and walks the round with them.",
            "Owls nest in the old tower, and the stones under it are white.",
            "The baker's donkey stops at every door where it was once given a carrot.",
            "Swallows built under the eaves of the baths, and a board was put under each nest.",
            "The beekeeper's bees swarmed on the <nth> and settled on a statue's head.",
            "A heron stood in the shallow pool by the bridge for most of the morning.",
        ],
        "Mending and building": [
            "The roof of the granary was patched with new thatch, which took <3-9> days.",
            "The great doors of the granary were oiled, and they no longer groan when they open.",
            "A wall by the east gate that had leaned for years was taken down and built up again.",
            "The steps to the upper square were worn, and <10-40> new ones were cut.",
            "Scaffolding stands round the old tower, and the workmen eat their lunch at the top.",
            "The drain in the lower square was cleared, and the puddle that had been there for years is gone.",
            "The clock over the market was stopped for a day while its hands were gilded.",
            "The plaster in the chapel was painted blue, with <30-90> small gold stars.",
            "A new well was dug behind the baths, <8-24> fathoms deep.",
            "The watchmen's hut was given a second window, so that they can see both roads.",
            "Loose cobbles were taken up in the long street and laid again before the feast.",
        ],
        "Found and given": [
            "A silver ring was found in the cold pool and is kept at the baths for its owner.",
            "Someone left <5-20> crowns in a bowl by the well, with no note.",
            "A lost goat was returned to its owner on the <nth>, much fatter than it had left.",
            "Blankets were given to the almshouse before the cold came, <30-90> in all.",
            "A basket of kittens was left at the inn door, and they all have homes now.",
            "A glove with a hole in the thumb hangs on the gate, waiting to be claimed.",
            "The poor box by the chapel was emptied and gave <40-160> crowns to the almshouse.",
            "A merchant gave the city a statue of a horse, and nobody can agree where to put it.",
            "Old coins turned up under a floor in the tannery, and children were shown them.",
            "A traveller's hat, blue with a white feather, is at the customs house.",
        ],
        "Stars and seasons": [
            "The first frost came on the <nth>, and the fountains in the upper square were turned off.",
            "The moon rose red over the hill, and people came out of the inns to look at it.",
            "A shower of falling stars was seen from the walls for an hour after dusk.",
            "The wind blew from the sea for <3-9> days, and everything in the city tasted of salt.",
            "The days are growing shorter, and the lamps are lit before the market closes.",
            "Fog lay on the river until noon on the <nth>, and the boats rang their bells.",
            "A rainbow stood over the docks in the morning, and by noon it was raining again.",
            "The coldest night of the winter was the <nth>, when the well by the square froze.",
            "Dew was heavy on the fields, and the gardeners' boots were soaked by sunrise.",
            "Summer lightning was seen over the hills, too far away to hear.",
        ],
        "Weddings and namings": [
            "A wedding on the <nth> filled the square with ribbons, and they were still there three days later.",
            "The bride wore a coat that had been her grandmother's, with <6-20> silver buttons on it.",
            "A naming was held at the chapel, and the baby slept through all of it.",
            "The wedding bread was as long as the table, and everyone tore off a piece.",
            "Rice was thrown from the balcony, and the sparrows were grateful for it.",
            "A groom came late because his horse would not cross the bridge, and nobody minded.",
            "<10-30> lamps were lit for the naming, one for each person at the table.",
            "The wedding band went on until the candles were gone, and then went on in the dark.",
        ],
        "The almshouse": [
            "The almshouse has <12-40> beds, and two of them are by the stove.",
            "Soup at the almshouse is made from whatever the market leaves at noon.",
            "A retired sailor at the almshouse carves whistles and gives them to children.",
            "The roof of the almshouse was mended with new tiles, <200-900> in all.",
            "Old coats are sorted at the almshouse by size, and the small ones go first.",
            "The almshouse garden has <4-12> rows of cabbages and one very large pumpkin.",
            "Someone leaves a jar of honey at the almshouse door on the first day of every month.",
        ],
        "Games and pastimes": [
            "Stones were skipped across the river on the <nth>, and the best throw went <9-30> times.",
            "A game of draughts at the inn has gone on for <3-9> evenings and is not yet finished.",
            "Kites were flown from the walls, and one shaped like a fish caught on the old tower.",
            "The children's race round the square had <20-70> runners and one dog.",
            "Wooden tops were sold at the market, and by evening the whole lane was spinning them.",
            "A riddle was chalked on the well, and nobody has solved it yet.",
            "Archers shot at a straw bear in the lower field, and the bear lost an ear.",
            "The longest jump on the sandy bank was <3-6> paces, made by a boy in bare feet.",
        ],
        "Messages": [
            "A runner brought a letter from the hill towns, and it had to be dried by the fire before it was read.",
            "Pigeons carry messages to the north valley in <2-6> hours when the wind is behind them.",
            "A letter went to the baker's instead of the tailor's, and the baker kept it warm.",
            "The message board by the wells was cleared on the <nth>, and <20-60> old notes were burned.",
            "A traveller asked for a letter to be read aloud to the whole inn, and it was mostly about cheese.",
            "Ink from the school is sold to anyone who needs it, at <2-5> crowns a bottle.",
        ],
        "The kitchens": [
            "The kitchens at the inn bake a pie for the feast that takes <10-30> eggs and a whole wheel of cheese.",
            "A cook from the hill towns brought a recipe for beans and smoked ham, and it was copied out <6-20> times.",
            "The great kettle in the almshouse kitchen holds enough soup for <40-120> people.",
            "Spices came in small paper twists, and a twist of saffron cost <5-12> crowns.",
            "A row of copper pots hangs over the stove, and the smallest is used for melting butter.",
            "The kitchen at the baths serves hot pies after dark, to anyone with a coin.",
            "Dried mushrooms are strung across the kitchen ceiling like beads on a necklace.",
            "A cook dropped a jar of honey on the stairs, and the stairs were sticky for a week.",
            "Flour sacks are shaken out in the yard, and the sparrows wait for it every evening.",
        ],
        "Night and watch": [
            "The watch changes at <time>, and the new men bring their own lamps.",
            "A night watchman found a sleeping fox in the doorway of the tannery and walked round it.",
            "The lamplighter starts at the docks and ends at the east gate, which takes him <40-90> minutes.",
            "On the longest night of the year the watch was given spiced wine by the innkeeper.",
            "The city gates are closed at dusk, and a small door is left open for late travellers.",
            "A bell is rung from the docks when fog comes in, <3-6> times in a row.",
            "The watch walks in pairs, and one of each pair carries a whistle on a string.",
            "The night watch keeps a fire in an iron basket by the east gate, and people stop to warm their hands.",
        ],
        "The river": [
            "The river ran high on the <nth>, and the ferry waited until the afternoon to cross.",
            "A barge of bricks came down from the hill kilns, so heavy that it sat low in the water.",
            "The washing stones by the river are busy on the first day of the month, when the sheets are done.",
            "A boy caught a trout as long as his arm and carried it through the market to show it.",
            "Willow branches are cut by the river in the spring, and the basket makers carry them off in bundles.",
            "The river froze along its edges, and children slid across the ice by the lower bridge.",
            "A swan has taken over the pond by the mill and chases every dog that comes near it.",
            "Reeds were cut along the river for thatch, <20-60> bundles in a single morning.",
            "The ferry rope was changed for a new one, and the old one was cut up for doormats.",
        ],
        "Dyers and tanners": [
            "Blue cloth is dyed with woad, and the dyers' hands stay blue until the next feast.",
            "The tannery works at the edge of the city now, after the baths asked it to move.",
            "A length of red cloth was hung from the bridge to dry, and it could be seen from the docks.",
            "Hides are soaked in the long vats behind the tannery for <6-14> days.",
            "The dyers sold their last batch of yellow at the market, at <3-7> crowns an ell.",
            "Gloves of soft deerskin are made by two sisters near the north gate, who sing while they sew.",
            "A belt with a brass fish for a buckle was made for the ferry keeper, who wears it every day.",
            "The leather yard smells of oak bark in the afternoon and of supper in the evening.",
        ],
        "Children": [
            "Children chalked a map of the whole city on the stones of the lower square.",
            "A swing was hung from the big ash tree by the river, and there is a queue for it every evening.",
            "<8-30> children learned to row in the calm water behind the docks.",
            "A girl brought a snail to lessons in a small wooden box, and it came home with a new name.",
            "The youngest children slept through the puppet show, but they were carried in again for the end.",
            "Marbles made of clay are fired at the pottery, <40-120> at a time, and given away.",
            "A boy climbed the old tower and forgot the number of steps on the way down.",
            "The children's feast ended with a tug of war across the stream, and both teams fell in.",
        ],
        "Old stories": [
            "An old story says the city was built on the back of a sleeping turtle, and the hill is its shell.",
            "The innkeeper tells of a king who traded a crown for a cheese and was very pleased with it.",
            "A song about the bridge has <12-30> verses, and nobody can remember the ones in the middle.",
            "It is said that the statue by the fountain winks at people who drop a coin in the water.",
            "The oldest house in the city has a door so low that its owner bows to come in.",
            "A legend tells of a bell at the bottom of the bay that rings on calm nights.",
            "Grandmothers say that the lamps by the river are lit for sailors who are still on their way home.",
        ],
        "The old tower": [
            "The stairs of the old tower have <120-300> steps, and the last few are very steep.",
            "From the top of the old tower the docks, the fields and the hill road can all be seen at once.",
            "A lamp is lit in the old tower on foggy nights, and the boats steer by it.",
            "The keeper of the old tower grows tomatoes in pots on the highest landing.",
            "Visitors to the old tower leave a coin in the bowl, and the bowl held <30-120> crowns on the <nth>.",
            "The bells of the old tower are rung by hand, and it takes <4-8> people to ring them all.",
        ],
    },
}

# ---------------------------------------------------------------- what a padding sentence may not hold

GLOBAL_BANNED = ("report", "reports", "reported", "reporting", "percent", "reliable", "reliably", "unreliable", "reliability", "accurate",
                 "accurately", "accuracy", "inaccurate", "error", "errors", "mistake", "mistakes", "mistaken", "wrong", "wrongly", "correct",
                 "correctly", "right", "likely", "unlikely", "probably", "probability", "chance", "chances", "odds", "risk", "risks", "safe",
                 "safely", "safety", "trust", "certain", "certainly", "sure", "surely", "usually", "often", "sometimes", "rarely", "seldom",
                 "never", "always", "independent", "independently", "below", "above", "question", "outcome", "outcomes", "source", "sources",
                 "rate", "rates", "evidence", "draw", "draws", "random", "randomly")
STORY_BANNED = {
    "sensors": ("alarm", "alarms", "pump", "pumps", "fail", "fails", "failed", "failing", "failure", "failures", "breakdown", "shutdown",
                "leak", "leaks", "fault", "faults", "faulty", "broken", "broke", "repair", "repairs", "repaired", "maintenance", "sensor",
                "sensors", "monitor", "monitors", "probe", "probes", "gauge", "gauges", "meter", "meters", "logger", "camera", "plant",
                "plants", "index"),
    "screening": ("positive", "negative", "confirm", "confirms", "confirmed", "syndrome", "examination", "examinations", "examine",
                  "examined", "patient", "patients", "diagnosis", "diagnosed", "symptom", "symptoms", "treatment", "treated", "illness",
                  "disease", "test", "tests", "tested", "testing", "scan", "scans", "assay", "reading", "readings", "result", "results",
                  "analysis", "trace", "recording", "recordings", "marker", "panel", "panels", "reader", "readers"),
    "league": ("win", "wins", "winning", "won", "winner", "lose", "loses", "losing", "lost", "loss", "drew", "match", "matches", "play",
               "plays", "playing", "played", "player", "players", "score", "scores", "scored", "goal", "goals", "saturday", "opponent",
               "form", "model", "models", "index", "forecast", "forecasts", "tipster", "guide", "line", "lines", "weather", "side", "sides",
               "fitness", "fit", "injury", "injuries", "training", "pitch", "squad", "programme"),
    "orrin": ("majority", "pass", "passes", "passed", "passing", "fail", "fails", "failed", "charter", "charters", "vote", "votes", "voted",
              "session", "sessions", "assembly", "debate", "debated", "count", "counts", "counted", "tally", "poll", "polls", "canvass",
              "ballot", "ballots", "survey", "surveys", "sounding", "soundings", "ledger", "whip", "clerk", "clerks", "archivist",
              "archivists", "herald", "heralds", "miller", "millers", "scribe", "scribes", "ferryman", "ferrymen", "glassmaker",
              "glassmakers", "weaver", "weavers", "gazette", "crier", "broadsheet", "bulletin", "noticeboard", "courier", "digest", "slate",
              "almanac", "supplement", "committee", "draft", "ward", "wards", "tide", "tides"),
}
RATE_LIKE = re.compile(r"%|\bper cent\b|\b\d+ of\b|\bout of \d|\bin \d+ (?:of|cases)\b|\bone in\b", re.IGNORECASE)
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Sunday")          # the league's event is on a Saturday
SLOT = re.compile(r"<(\$?\d+-\d+|days|day|date|time|month|nth)>")
GROUP = {"day": "(?:" + "|".join(DAYS) + ")", "days": f"(?:{'|'.join(DAYS)}) and (?:{'|'.join(DAYS)})", "date": rf"\d{{1,2}} (?:{'|'.join(MONTHS)})",
         "time": r"\d{1,2}:\d{2}", "month": "(?:" + "|".join(MONTHS) + ")", "nth": r"\d{1,2}(?:st|nd|rd|th)"}


def names_of(domain: str) -> list[str]:
    """Every source, relay and mediator a cover story can name, in lower case."""
    d = ren.DOMAINS[domain]
    return [s.lower() for s in (*d["sources"], *d["relays"], d["mediator"])]


def violations(text: str, story: str) -> list[str]:
    """What a padding sentence or a heading holds that it may not, for a cover story."""
    low = text.lower()
    out = [f"word: {w}" for w in GLOBAL_BANNED + STORY_BANNED[story] if re.search(rf"\b{re.escape(w)}\b", low)]
    out += [f"source: {n}" for n in names_of(story) if n in low]
    if RATE_LIKE.search(text):
        out.append("rate-like: " + RATE_LIKE.search(text).group(0))
    if re.search(r":(?!\d\d)", text) or "?" in text:
        out.append("a colon or a question mark")
    return out


def sections(story: str) -> list[tuple[str, list[str]]]:
    return list(OWN[story].items()) + ([] if story == "orrin" else list(SHARED.items()))


@functools.lru_cache(maxsize=None)
def patterns(story: str) -> tuple:
    """Every sentence of a story's bank as (heading, index, pattern of the sentence without its last stop)."""
    out = []
    for head, temps in sections(story):
        for j, t in enumerate(temps):
            assert t.endswith(".") and ". " not in t, t
            parts = SLOT.split(t[:-1])
            rx = "".join(re.escape(p) if i % 2 == 0 else (r"[\d,]+" if p.startswith("$") else r"\d+" if p[0].isdigit() else GROUP[p])
                         for i, p in enumerate(parts))
            out.append((head, j, re.compile("^" + rx + "$")))
    return tuple(out)


def fill(template: str, rng) -> str:
    """A sentence with its slots filled from the item's generator."""
    def value(slot: str) -> str:
        if slot == "day":
            return DAYS[int(rng.integers(len(DAYS)))]
        if slot == "days":
            a, b = sorted(int(i) for i in rng.choice(len(DAYS), size=2, replace=False))
            return f"{DAYS[a]} and {DAYS[b]}"
        if slot == "date":
            return f"{int(rng.integers(1, 29))} {MONTHS[int(rng.integers(12))]}"
        if slot == "month":
            return MONTHS[int(rng.integers(12))]
        if slot == "time":
            return f"{int(rng.integers(7, 21))}:{int(rng.integers(4)) * 15:02d}"
        if slot == "nth":
            n = int(rng.integers(2, 29))
            return f"{n}" + ("th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))
        lo, hi = (int(x) for x in slot.lstrip("$").split("-"))
        n = int(rng.integers(lo, hi + 1))
        return f"{n:,}" if slot.startswith("$") else str(n)
    return SLOT.sub(lambda m: value(m.group(1)), template)


# ---------------------------------------------------------------- the views

def facts(item: dict) -> tuple[list[str], list[str], str]:
    """r2a's paragraphs before the question, its statements one by one, and the question."""
    paras = v1.render(item, "r2a").split("\n\n")
    w = v1.words(ren.domain_of(item), item)
    statements = [ren.cap(v1.sentence(s, w, "a")) for s in item["world"]["statements"]]
    if " ".join(statements) != paras[-2]:
        sys.exit(f"{item['id']}: the statements are not r2a's last paragraph")
    return paras[:-1], statements, paras[-1]


def padding(item: dict) -> list[tuple[str, str]]:
    """The item's padding as (heading or paragraph, text), the same for its three long views."""
    rng = env.rng_for(VERSION, "padding", item["id"])
    secs = sections(ren.domain_of(item))
    out: list[tuple[str, str]] = []
    total = 0
    for i in rng.permutation(len(secs)):
        head, temps = secs[int(i)]
        sents = [fill(temps[int(j)], rng) for j in rng.permutation(len(temps))]
        part, k = [("head", head)], 0
        while k < len(sents):
            n = int(rng.integers(3, 6))
            part.append(("para", " ".join(sents[k:k + n])))
            k += n
        for kind, text in part:
            if total >= TARGET:
                break
            out.append((kind, text))
            total += len(text) + 2
        if total >= TARGET:
            break
    if out[-1][0] == "head":
        out.pop()
    return out


def halfway(pad: list[tuple[str, str]]) -> int:
    """The section boundary nearest the middle of the padding, by characters."""
    ends = np.cumsum([len(t) + 2 for _, t in pad])
    heads = [i for i, (kind, _) in enumerate(pad) if kind == "head" and i > 0]
    return min(heads, key=lambda i: abs(ends[i - 1] - ends[-1] / 2))


def off_topic(item: dict, statements: list[str]) -> list[str]:
    """os: the statements with six bank sentences among them."""
    rng = env.rng_for(VERSION, "os", item["id"])
    temps = [t for _, ts in sections(ren.domain_of(item)) for t in ts]
    extra = [fill(temps[int(j)], rng) for j in rng.choice(len(temps), size=OFF_TOPIC, replace=False)]
    n = len(statements)
    slots = [1 + round(k * (n - 2) / (OFF_TOPIC - 1)) for k in range(OFF_TOPIC)] if n - 1 >= OFF_TOPIC else [round(k * n / (OFF_TOPIC - 1)) for k in range(OFF_TOPIC)]
    out = []
    for i in range(n + 1):
        out += [e for e, s in zip(extra, slots) if s == i]
        if i < n:
            out.append(statements[i])
    return out


def scatter(item: dict, pad: list[tuple[str, str]], body: list[str], statements: list[str]) -> list[str]:
    """ls: each piece of the facts a paragraph of its own, spread evenly, padding before the first and after the last."""
    pieces = body[:-1] + statements
    at, last = [], 0
    for i in range(len(pieces)):
        k = max(round((i + 1) * len(pad) / (len(pieces) + 1)), last + 1)
        if pad[k - 1][0] == "head":          # never between a heading and its first paragraph
            k += 1
        at.append(k)
        last = k
    out, j = [], 0
    for i, (_, text) in enumerate(pad):
        while j < len(at) and at[j] == i:
            out.append(pieces[j])
            j += 1
        out.append(text)
    return out + pieces[j:]


def render(item: dict, view: str) -> str:
    """One view of an item. ``item`` holds the id and the world only (EXP-0100's ``render`` refuses more)."""
    body, statements, question = facts(item)
    if view == "os":
        return "\n\n".join(body[:-1] + [" ".join(off_topic(item, statements)), question])
    pad = padding(item)
    texts = [t for _, t in pad]
    if view == "lb":
        paras = body + texts
    elif view == "lm":
        h = halfway(pad)
        paras = texts[:h] + body + texts[h:]
    elif view == "ls":
        paras = scatter(item, pad, body, statements)
    else:
        raise ValueError(view)
    return "\n\n".join(paras + [question])


# ---------------------------------------------------------------- reading a view back

def bank_match(sentence: str, story: str) -> tuple | None:
    """The template a sentence is, or None. Raises if it is more than one."""
    hits = [(head, j) for head, j, rx in patterns(story) if rx.match(sentence)]
    if len(hits) > 1:
        raise ValueError(f"a sentence that is two templates: {sentence[:60]}")
    return hits[0] if hits else None


def read_back(text: str, view: str, item: dict) -> dict:
    """The padding of a view, with the padding taken out leaving EXP-0100's r2a text exactly.
    Raises on anything else: a sentence of neither the bank nor r2a, a sentence used twice, a fact changed."""
    story = ren.domain_of(item)
    heads = {h for h, _ in sections(story)}
    paras = text.split("\n\n")
    kept, used, seen_heads, chars = [], [], [], 0
    for p in paras:
        if p in heads:
            seen_heads.append(p)
            chars += len(p) + 2
            continue
        sents = v1.split_sentences(p)
        found = [bank_match(s, story) for s in sents]
        if all(f is not None for f in found):
            used += found
            chars += len(p) + 2
        elif any(f is not None for f in found):
            if view != "os":
                raise ValueError("padding and facts in one paragraph")
            kept.append(". ".join(s for s, f in zip(sents, found) if f is None) + ".")
            used += [f for f in found if f is not None]
        else:
            kept.append(p)
    if len(set(used)) != len(used) or len(set(seen_heads)) != len(seen_heads):
        raise ValueError("a padding sentence or a heading used twice")
    if view == "os":
        if seen_heads or len(used) != OFF_TOPIC:
            raise ValueError("os: not six sentences of the bank")
    else:
        at = [paras.index(h) for h in seen_heads]
        if not seen_heads or any(i + 1 >= len(paras) for i in at) or not 19000 <= chars <= 21500:
            raise ValueError(f"the padding: {chars} characters, {len(seen_heads)} sections")
    body, statements, question = facts(item)
    if not kept or kept[-1] != question or paras[-1] != question:
        raise ValueError("the question is not last")
    if view == "ls":
        first = len(body) - 1
        if len(kept) != first + len(statements) + 1:
            raise ValueError("ls: the facts are not each a paragraph of its own")
        kept = kept[:first] + [" ".join(kept[first:-1])] + [question]
    if "\n\n".join(kept) != v1.render(item, "r2a"):
        raise ValueError("with the padding taken out the text is not r2a")
    return {"sentences": len(used), "sections": len(seen_heads), "characters": chars}


def positions(text: str, item: dict) -> dict[str, float]:
    """Where each statement stands in a view, as a share of the text's length."""
    _, statements, _ = facts(v1.blind(item))
    return {s["sid"]: round(text.index(t) / len(text), 4) for s, t in zip(item["world"]["statements"], statements)}


# ---------------------------------------------------------------- what a wrong answer matches

def misreadings(item: dict) -> dict[tuple, float]:
    """Log-odds an answer would have if the reader had made one slip, by slip."""
    w = item["world"]
    st = w["statements"]
    ref = env.logit(item["posterior"])
    out: dict = {}                       # the specific slips first: on a tie the first in this order is named
    for s in st:
        if s["role"] == "relay":         # relays of one source give the same slip, so the first stands for them all
            out.setdefault(("a relay counted as a source of its own", s["of"]), ref + env.naive_llr(w, s))
            continue
        if s["role"] == "uninformative":
            continue
        cluster = [t for t in st if t["sid"] == s["sid"] or t.get("of") == s["sid"]]
        ids = {t["sid"] for t in cluster}
        rest = [t for t in st if t["sid"] not in ids]
        if rest:
            out[("a statement left out", s["sid"])] = env.logit(env.posterior({**w, "statements": rest}))
        flipped = [{**t, "says": 1 - t["says"]} if t["sid"] in ids else t for t in st]
        q = env.posterior({**w, "statements": flipped})
        if 0 < q < 1:
            out[("a report read the other way", s["sid"])] = env.logit(q)
    out[("the prior left out", "")] = ref - env.logit(w["prior"])
    out[("every report counted as independent", "")] = env.logit(item["rules"]["independent"])
    return out


def explain(item: dict, lo: float) -> dict:
    """The nearest slip to an answer's log-odds, and how near."""
    found = misreadings(item)
    (kind, sid), near = min(found.items(), key=lambda kv: abs(kv[1] - lo))
    d = abs(near - lo)
    return {"match": kind if d <= TOL else "no match", "statement": sid if d <= TOL else "", "distance": round(float(d), 4),
            "exact": bool(d <= EXACT), "nearest": kind, "candidates": len(found)}


# ---------------------------------------------------------------- calls

def plan() -> list[dict]:
    out = []
    for it in v1.probe_items():
        b = v1.blind(it)
        for view in VIEWS:
            text = render(b, view)
            for s in SAMPLES[view]:
                out.append({"id": f"{it['id']}.{view}.s{s}", "view": view, "sample": s, "item": it, "text": text,
                            "agent": e83.AGENT["high"], "prompt": text + e83.ASK_P})
    return out


def check_ids() -> list[str]:
    """The form check: every view, first sample, on the first item of F2 and of F3."""
    first = {}
    for c in plan():
        if c["item"]["family"] in v1.CHECK_FAMILIES and c["sample"] == 1:
            first.setdefault((c["item"]["family"], c["view"]), c["id"])
    return sorted(first.values())


def bank_texts() -> dict:
    return {"shared": SHARED, "own": OWN, "banned": {"global": GLOBAL_BANNED, "story": STORY_BANNED, "rate_like": RATE_LIKE.pattern}}


def prepare(a: argparse.Namespace) -> None:
    env.need_drive()
    OUT.mkdir(parents=True, exist_ok=True)
    cs = plan()
    calls = [{"id": c["id"], "agent": c["agent"], "prompt": c["prompt"]} for c in cs]
    path = OUT / "calls.jsonl"
    path.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in calls), encoding="utf-8")
    definition = (e83.e27.e25.REPO / ".claude" / "agents" / f"{e83.AGENT['high']}.md").read_text(encoding="utf-8")
    record = {"experiment": "EXP-0109", "version": VERSION, "calls": len(calls), "views": list(VIEWS), "samples": {k: len(v) for k, v in SAMPLES.items()},
              "effort": EFFORT, "items": "EXP-0100's probe_items, draw " + str(v1.DRAW), "base_replies": f"{v1.RUN}, view r2a", "form_check": check_ids(),
              "prompt_characters_by_view": {v: int(np.mean([len(c["prompt"]) for c in cs if c["view"] == v])) for v in VIEWS},
              "sha256_bank": hashlib.sha256(json.dumps(bank_texts(), sort_keys=True, default=list).encode()).hexdigest(),
              "sha256_fixed_texts": hashlib.sha256(json.dumps({**v1.fixed_texts(), "definition": definition}, sort_keys=True).encode()).hexdigest(),
              "sha256_calls": hashlib.sha256(path.read_bytes()).hexdigest()}
    (OUT / "prepared.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    if not a.dry:
        e23.emit(argparse.Namespace(run=RUN, items=str(path)))
    print(json.dumps({k: v for k, v in record.items() if k != "form_check"}, indent=1))
    print(f"[prepare] {len(calls)} calls, {len(record['form_check'])} in the form check" + ("; dry, nothing emitted" if a.dry else ""))


def run(a: argparse.Namespace) -> None:
    """EXP-0088's call (effort named on the command line) in EXP-0083's loop."""
    import exp0088_s3p_ledger_dev as e88  # noqa: PLC0415
    assert e88.EFFORT == EFFORT
    env.need_drive()
    d = e23.run_dir(RUN)
    only = set(check_ids()) if a.check else None
    todo = [c for c in e23.calls(d) if not (d / "inbox" / f"{c['id']}.txt").exists()
            and (only is None or c["id"] in only or c.get("retry_of") in only)][: a.n]
    print(f"[run] {len(todo)} calls to make", flush=True)
    stop = threading.Event()

    def guarded(c: dict) -> str:
        if stop.is_set():
            return f"{c['id']} skipped"
        msg = e88.one(d, c)
        if "error" in msg and e83.LIMIT.search(msg):
            stop.set()
        return msg

    done = errors = 0
    with cf.ThreadPoolExecutor(e83.WORKERS) as ex:
        for i, msg in enumerate(ex.map(guarded, todo), 1):
            done += " ok " in msg
            errors += "error" in msg
            if "error" in msg or i % 30 == 0 or i == len(todo):
                print(f"[run] {i}/{len(todo)} {msg}", flush=True)
    print(f"[run] {done} answered, {errors} errors" + ("; stopped on a usage limit, run again after the reset" if stop.is_set() else ""))


def formcheck(a: argparse.Namespace) -> None:
    """Whether each reply of the form check has a readable probability. No score is computed or shown."""
    env.need_drive()
    d = e23.run_dir(RUN)
    want = set(check_ids())
    seen = good = 0
    for c in plan():
        path = d / "inbox" / f"{c['id']}.txt"
        if c["id"] not in want or not path.exists():
            continue
        reply = path.read_text(encoding="utf-8")
        ok = sc.parse_probability(reply) is not None
        seen += 1
        good += ok
        print(f"{'ok ' if ok else 'NO '} {c['id']}")
        if not ok or a.show:
            print("    | " + reply.replace("\n", "\n    | "))
    print(f"[formcheck] {good} of {seen} have a readable probability ({len(want)} in the check; the texts stand if at least {CHECK_MIN} do)")


# ---------------------------------------------------------------- scoring

def interval(d) -> dict | None:
    d = np.asarray(d, dtype=float)
    return {k: round(v, 4) for k, v in sc.paired_interval(d, np.arange(len(d))).items()} if len(d) >= 8 else None


def score(a: argparse.Namespace) -> None:
    env.need_drive()
    d = e23.run_dir(RUN)
    e23.ingest(argparse.Namespace(run=RUN))
    recs = {r["id"]: r for r in e23.records(d)}
    old = {r["id"]: r for r in e23.records(e23.run_dir(v1.RUN))}          # EXP-0100's record, read only
    items = {it["id"]: it for it in v1.probe_items()}
    lo_ref = {i: env.logit(it["posterior"]) for i, it in items.items()}
    base: dict = {}
    for i in items:
        r = v1.pick(old, f"{i}.r2a.s1")
        p = None if r is None else sc.parse_probability(r["reply"])
        base[i] = None if r is None else float(sc.logit(sc.UNPARSED if p is None else p))
    if any(v is None for v in base.values()):
        sys.exit(f"EXP-0100's r2a replies are missing for {sum(v is None for v in base.values())} items; nothing to compare with")
    base_err = {i: abs(base[i] - lo_ref[i]) for i in items}
    rows, where = [], {}
    for c in plan():
        it, view, s = c["item"], c["view"], c["sample"]
        if (it["id"], view) not in where:
            where[(it["id"], view)] = positions(c["text"], it)
        r = v1.pick(recs, c["id"])
        row = {"id": c["id"], "item": it["id"], "view": view, "sample": s, "family": it["family"], "size": it["cell"]["size"],
               "statements": len(it["world"]["statements"]), "reference": it["posterior"], "got": r is not None}
        if r is not None:
            p = sc.parse_probability(r["reply"])
            lo = float(sc.logit(sc.UNPARSED if p is None else p))
            row.update(readable=p is not None, p=sc.UNPARSED if p is None else p, logodds=lo, error=lo - lo_ref[it["id"]], canary_ok=r["canary_ok"],
                       id_of_record=r["id"], usage=e83.cli_usage(d, r["id"]))
            if abs(row["error"]) > TOL and row["readable"]:
                row["slip"] = explain(it, lo)
                if row["slip"]["statement"]:
                    at = where[(it["id"], view)][row["slip"]["statement"]]
                    row["slip"]["position"] = at
                    row["slip"]["third"] = ("first", "middle", "last")[min(int(at * 3), 2)]
        rows.append(row)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "replies.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows), encoding="utf-8")
    got = [r for r in rows if r["got"]]
    out: dict = {"experiment": "EXP-0109", "version": VERSION, "calls": len(rows), "answered": len(got), "unreadable": sum(not r["readable"] for r in got),
                 "canary_failures": sum(not r["canary_ok"] for r in recs.values()),
                 "models": sorted({m for r in got for m in r["usage"]["models"]}),
                 "tokens": int(sum(u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in (r["usage"] for r in got))),
                 "cost_usd": round(float(sum(r["usage"]["cost_usd"] or 0 for r in got)), 2),
                 "base": {"what": "EXP-0100's r2a reply to the same item", "largest_abs_logodds_error": round(max(base_err.values()), 4)}, "views": {}}

    def item_errors(views: tuple) -> dict[str, float]:
        """Each item's mean absolute error over the views' samples, where every sample is in."""
        out_ = {}
        for i in items:
            rs = [r for r in got if r["item"] == i and r["view"] in views]
            if len(rs) == sum(len(SAMPLES[v]) for v in views):
                out_[i] = float(np.mean([abs(r["error"]) for r in rs]))
        return out_

    for view in VIEWS:
        sub = [r for r in got if r["view"] == view]
        if not sub:
            continue
        e = item_errors((view,))
        row = {"replies": len(sub), "unreadable": sum(not r["readable"] for r in sub),
               "mean_abs_logodds_error": round(float(np.mean([abs(r["error"]) for r in sub])), 4), "largest": round(float(max(abs(r["error"]) for r in sub)), 4),
               f"off_by_more_than_{TOL}": int(sum(abs(r["error"]) > TOL for r in sub)), f"off_by_more_than_{WIDE}": int(sum(abs(r["error"]) > WIDE for r in sub)),
               "less_base_abs_logodds_error": interval([e[i] - base_err[i] for i in e]),
               "shift_from_base_logodds": interval([float(np.mean([r["logodds"] for r in sub if r["item"] == i])) - base[i] for i in e])}
        if len(SAMPLES[view]) == 2:
            two = [(next(r["logodds"] for r in sub if r["item"] == i and r["sample"] == 1), next(r["logodds"] for r in sub if r["item"] == i and r["sample"] == 2))
                   for i in e]
            row["two_samples_mean_abs_gap_logodds"] = round(float(np.mean([abs(x - y) for x, y in two])), 4)
            row["two_samples_within_0.0001"] = int(sum(abs(x - y) <= 1e-4 for x, y in two))
        row["tokens_a_call"] = round(float(np.mean([u["input"] + u["cache_write"] + u["cache_read"] + u["output"] for u in (r["usage"] for r in sub)])), 1)
        row["output_tokens_a_call"] = round(float(np.mean([r["usage"]["output"] for r in sub])), 1)
        row["seconds_a_call"] = round(float(np.mean([r["usage"]["seconds"] for r in sub])), 1)
        out["views"][view] = row
    long_rows = [r for r in got if r["view"] in LONG]
    pooled = item_errors(LONG)
    ci = interval([pooled[i] - base_err[i] for i in pooled])
    off = sum(abs(r["error"]) > TOL for r in long_rows)
    out["long_views_pooled"] = {"replies": len(long_rows), "items_complete": len(pooled), "less_base_abs_logodds_error": ci, f"off_by_more_than_{TOL}": int(off),
                                f"off_by_more_than_{WIDE}": int(sum(abs(r["error"]) > WIDE for r in long_rows))}
    out["length_costs_accuracy"] = bool((ci and ci["low"] > 0) or off >= LONG_OFF)
    slips = [r for r in got if "slip" in r]
    out["slips"] = {"replies_off_by_more_than_0.02": len(slips),
                    "by_view_and_match": dict(Counter(f"{r['view']}: {r['slip']['match']}" + (" (exact)" if r["slip"]["exact"] else "") for r in slips)),
                    "left_out_by_third_of_the_document": dict(Counter(f"{r['view']}: {r['slip']['third']} third" for r in slips if r["slip"]["match"] == "a statement left out")),
                    "each": [{"id": r["id"], "p": r["p"], "reference": round(r["reference"], 4), "error": round(r["error"], 4), **r["slip"]} for r in slips]}
    print(json.dumps(out, indent=1))
    (OUT / "score.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"[score] written to {OUT / 'score.json'}; one line a reply in {OUT / 'replies.jsonl'}")


# ---------------------------------------------------------------- self-test (no model)

def refused(text: str, view: str, item: dict) -> bool:
    try:
        read_back(text, view, item)
    except ValueError:
        return True
    return False


def selftest(a: argparse.Namespace) -> None:
    env.need_drive()
    items = v1.probe_items()
    bank: dict = {}
    for story in ("sensors", "screening", "league", "orrin"):
        rng = env.rng_for(VERSION, "selftest", story)
        secs = sections(story)
        temps = [t for _, ts in secs for t in ts]
        bad = [(t, v) for t in temps for k in range(3) for s in [fill(t, rng)] for v in [violations(s, story)] if v]
        bad += [(h, v) for h, _ in secs for v in [violations(h, story)] if v]
        two = sum(len({(h, j) for h, j, rx in patterns(story) if rx.match(fill(t, rng)[:-1])}) != 1 for t in temps)
        bank[story] = {"sentences": len(temps), "sections": len(secs), "characters": sum(len(t) for t in temps),
                       "rule_broken": [f"{t[:60]} <- {v}" for t, v in bad][:12], "broken": len(bad), "matched_by_two_templates": two,
                       "used_by_items": sum(ren.domain_of(it) == story for it in items)}
    ok: Counter = Counter()
    sizes: dict = {v: [] for v in VIEWS}
    broken = {"sensors": "The alarm in the corridor was tried out on Monday.", "screening": "A positive mood was felt in the office on Monday.",
              "league": "The team's win was toasted in the lounge on Monday.", "orrin": "A majority of the stalls were painted on Monday."}
    generic = ["About 40% of the chairs were taken on Monday.", "The canteen report was pinned up on Monday.", "The menu is usually changed on Monday."]
    for it in items:
        b = v1.blind(it)
        story = ren.domain_of(b)
        base = v1.render(b, "r2a")
        back = v1.recover(base, "r2a", b)
        ok["1 r2a, the text left when the padding is taken out, reads back to the item's facts and posterior (EXP-0100's parser)"] += (
            back["facts"] == ren.facts(it["world"]) and abs(env.posterior(v1.in_text_order(back["as_read"])) - it["posterior"]) < 1e-12)
        pad = padding(b)
        w = v1.words(story, b)
        own = {w["names"][s["sid"]].lower() for s in it["world"]["statements"]} | {n for n in (ren.name_table(b, story)["place"], ren.name_table(b, story)["unit"])}
        own |= {n.split()[-1] for n in w["names"].values() if n.split()[0] in set(ren.READERS.values())}       # the invented names of those who read a mediator
        sents = [s for k, t in pad if k == "para" for s in v1.split_sentences(t)]
        size = sum(len(t) + 2 for _, t in pad)
        joined = " ".join(t for _, t in pad)
        ok["2 the padding: 19,000 to 21,500 characters, no sentence twice, each of one template, no rule broken, no name of the item"] += (
            19000 <= size <= 21500 and len(set(sents)) == len(sents) and all(bank_match(s, story) is not None for s in sents)
            and not any(violations(s + ".", story) for s in sents) and not any(re.search(rf"\b{re.escape(n)}\b", joined) for n in own))
        texts = {v: render(b, v) for v in VIEWS}
        for view, text in texts.items():
            sizes[view].append(len(text))
            try:
                read_back(text, view, b)
                good = True
            except ValueError as err:
                print(f"NOT READ BACK {it['id']} {view}: {err}")
                good = False
            ok["3 every view, its padding taken out, is r2a exactly"] += good
            ok["4 no posterior printed"] += not (f"{it['posterior']:.4f}" in text or f"{it['posterior'] * 100:.1f}%" in text)
        ok["5 a sentence that breaks the bank's rules is flagged, and refused in every long view"] += all(
            violations(x, story) and all(refused(texts[v].replace("\n\n" + pad[1][1], "\n\n" + pad[1][1] + " " + x, 1), v, b) for v in LONG)
            for x in [broken[story], *generic])
        rates = re.findall(r"(\d+)%", base)
        swapped = lambda t, old, new: t.replace(old, new, 1)  # noqa: E731
        ok["6 a rate, a report or the base rate changed is refused in every view"] += all(
            refused(swapped(t, f"{rates[0]}%", f"{(int(rates[0]) + 7) % 90 + 5}%"), v, b)
            and refused(re.sub(r"reports: (\S+(?: \S+)?)\.", lambda m: "reports: " + next(x for x in w["words"] if x != m.group(1)) + ".", t, count=1), v, b)
            for v, t in texts.items())
        _, statements, _ = facts(b)
        ok["7 a statement taken out, or given twice, is refused in every view"] += all(
            refused(t.replace(("\n\n" if v == "ls" else " ") + statements[-1], "", 1) if v != "os" or len(statements) > 1 else "", v, b)
            and refused(t.replace(statements[-1], statements[-1] + (("\n\n" if v == "ls" else " ") + statements[-1]), 1), v, b)
            for v, t in texts.items())
        pieces = len(facts(b)[0]) - 1 + len(statements)
        paras = texts["ls"].split("\n\n")
        at = [paras.index(p) for p in facts(b)[0][:-1] + statements]
        kinds = [k for k, _ in pad]
        ok["8 ls: padding before the first fact and after the last, at least one padding paragraph between two facts, the question last"] += (
            at[0] > 0 and at[-1] < len(paras) - 2 and all(y - x >= 2 for x, y in zip(at, at[1:])) and len(at) == pieces and paras[-1] == facts(b)[2])
        ok["9 lm: the facts stand between two sections, with 35 to 65% of the padding before them"] += (
            (lambda t: 0.35 <= len(t.split(facts(b)[0][0])[0]) / len(t) <= 0.65)(texts["lm"])
            and kinds[halfway(pad)] == "head")
        order = texts["os"].split("\n\n")[-2]
        ok["10 os: r2a with six bank sentences in the statements' paragraph"] += (
            len(v1.split_sentences(order)) == len(statements) + OFF_TOPIC and texts["os"].count("\n\n") == base.count("\n\n"))
        planted = misreadings(it)
        ok["11 a planted slip is matched to its kind and its statement, exactly, wherever no other slip gives the same answer"] += all(
            (lambda g: g["exact"] and (g["match"], g["statement"]) == key)(explain(it, lo)) for key, lo in planted.items()
            if sum(abs(x - lo) <= EXACT for x in planted.values()) == 1 and abs(lo) < 6.9)
        ok["12 four distinct views, in a development cover story"] += len(set(texts.values()) | {base}) == 5 and story in ren.DEV_DOMAINS
    total = {str(k): len(items) * (len(VIEWS) if k in (3, 4) else 1) for k in range(1, 13)}
    counts = {k: f"{v} of {total[k.split(' ')[0]]}" for k, v in sorted(ok.items(), key=lambda kv: int(kv[0].split(" ")[0]))}
    more = True
    try:
        render(dict(items[0]), "lb")
        more = False
    except SystemExit:
        pass
    cs = plan()
    out = {"version": VERSION, "items": len(items), "views": list(VIEWS), "calls": len(cs), "form_check_calls": len(check_ids()), "bank": bank, "checks": counts,
           "an_item_with_more_than_id_and_world_refused": more,
           "view_characters": {v: {"mean": int(np.mean(s)), "longest": max(s)} for v, s in sizes.items()},
           "prompt_characters": {v: int(np.mean([len(c["prompt"]) for c in cs if c["view"] == v])) for v in VIEWS},
           "sha256_bank": hashlib.sha256(json.dumps(bank_texts(), sort_keys=True, default=list).encode()).hexdigest()}
    passed = (all(v.split(" of ")[0] == v.split(" of ")[1] for v in counts.values()) and len(counts) == 12 and more
              and all(b["broken"] == 0 and b["matched_by_two_templates"] == 0 and b["sentences"] >= 150 for b in bank.values())
              and len({c["id"] for c in cs}) == len(cs) == len(items) * sum(len(s) for s in SAMPLES.values()) and len(check_ids()) == 2 * len(VIEWS))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "selftest.json").write_text(json.dumps({**out, "passed": passed}, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))
    print(f"[selftest] {'ALL PASS' if passed else 'FAILED'}")
    sys.exit(0 if passed else 1)


def show(a: argparse.Namespace) -> None:
    for it in v1.probe_items():
        if a.id in (it["id"], "first") or (a.id in env.FAMILIES and it["family"] == a.id):
            print(render(v1.blind(it), a.view) + (e83.ASK_P if a.ask else ""))
            print(f"\n--- {it['id']}  posterior {it['posterior']:.4f}")
            return
    sys.exit(f"no item {a.id}")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn in (("selftest", selftest), ("prepare", prepare), ("run", run), ("formcheck", formcheck), ("score", score), ("show", show)):
        s = sub.add_parser(name)
        s.set_defaults(fn=fn)
        if name == "prepare":
            s.add_argument("--dry", action="store_true")
        if name == "run":
            s.add_argument("-n", type=int, default=10**9)
            s.add_argument("--check", action="store_true")
        if name == "formcheck":
            s.add_argument("--show", action="store_true")
        if name == "show":
            s.add_argument("--id", default="first")
            s.add_argument("--view", default="ls", choices=VIEWS)
            s.add_argument("--ask", action="store_true")
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()

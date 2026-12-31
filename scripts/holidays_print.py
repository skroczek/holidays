import json
from datetime import date, datetime, timedelta, timezone
import argparse
from gettext import gettext as tr
from holidays.constants import CATHOLIC, PUBLIC, UNOFFICIAL
from icalendar import Calendar, Event
import uuid
from holidays.countries.germany import Germany
from pathlib import Path
from typing import Optional

AUGSBURG = "augsburg"
PROTESTANT = "protestant"
FUN = "fun"

# Namespace for stable event UIDs. Never change it: calendar apps would treat every event as new.
UID_NAMESPACE = uuid.uuid5(uuid.NAMESPACE_URL, "https://github.com/skroczek/holidays")


class GermanyWithAugsburg(Germany):
    supported_categories = (CATHOLIC, PUBLIC, UNOFFICIAL, PROTESTANT, AUGSBURG, FUN)

    def _add_unless_public(self, name: str, day: date) -> None:
        """Add a holiday unless it is already a public holiday in this state."""
        public_holidays = Germany(years=self._year, subdiv=self.subdiv, language="de")
        if name not in public_holidays.get_list(day):
            self._add_holiday(name, day)

    def _populate_unofficial_holidays(self):
        self._add_holiday_feb_14(tr("Valentinstag"))
        self._add_holiday_oct_31(tr("Halloween"))
        self._add_holiday_dec_6(tr("Nikolaus"))

        # Heiliger Abend und Silvester
        self._add_holiday_dec_24(tr("Heiliger Abend"))
        self._add_holiday_dec_31(tr("Silvester"))

        # Muttertag: Zweiter Sonntag im Mai
        self._add_holiday_2nd_sun_of_may(tr("Muttertag"))

        # Bewegliche Feiertage auf Basis von Ostern
        easter = self._easter_sunday
        self._add_holiday(tr("Weiberfastnacht"), easter - timedelta(days=52))
        self._add_ash_monday(tr("Rosenmontag"))
        self._add_carnival_tuesday(tr("Faschingsdienstag"))
        self._add_ash_wednesday(tr("Aschermittwoch"))
        self._add_palm_sunday(tr("Palmsonntag"))
        self._add_holy_thursday(tr("Gründonnerstag"))
        self._add_holiday(tr("Karsamstag"), easter - timedelta(days=1))
        # In Brandenburg gesetzliche Feiertage
        self._add_unless_public(tr("Ostersonntag"), easter)
        self._add_unless_public(tr("Pfingstsonntag"), easter + timedelta(days=49))

        # Bewegliche Feiertage auf Basis des vierten Advents (letzter Sonntag vor dem 25. Dezember)
        christmas = date(self._year, 12, 25)
        fourth_advent = christmas - timedelta(days=christmas.isoweekday())
        for number, name in enumerate(
                (tr("Erster Advent"), tr("Zweiter Advent"), tr("Dritter Advent"), tr("Vierter Advent"))
        ):
            self._add_holiday(name, fourth_advent - timedelta(weeks=3 - number))
        self._add_holiday(tr("Totensonntag"), fourth_advent - timedelta(weeks=4))
        self._add_holiday(tr("Volkstrauertag"), fourth_advent - timedelta(weeks=5))

    def _populate_protestant_holidays(self):
        """Protestant holidays, where they are not public holidays anyway."""
        self._add_unless_public(tr("Reformationstag"), date(self._year, 10, 31))

        # Buß- und Bettag: Mittwoch vor dem 23. November
        nov_22 = date(self._year, 11, 22)
        self._add_unless_public(
            tr("Buß- und Bettag"), nov_22 - timedelta(days=(nov_22.isoweekday() - 3) % 7)
        )

    def _populate_fun_holidays(self):
        """Nerd- und Scherztage."""
        for month, day, name in (
                (1, 1, tr("Unix-Geburtstag")),
                (1, 21, tr("Internationaler Jogginghosentag")),
                (1, 28, tr("Europäischer Datenschutztag")),
                (2, 2, tr("Murmeltiertag")),
                (2, 9, tr("Tag der Pizza")),
                (3, 14, tr("Pi-Tag")),
                (3, 31, tr("World Backup Day")),
                (4, 4, tr("Tag des Fehlers 404")),
                (4, 12, tr("Yuri's Night")),
                (4, 26, tr("Alien-Tag")),
                (5, 4, tr("Star-Wars-Tag")),
                (5, 5, tr("Revenge of the Fifth")),
                (5, 25, tr("Handtuchtag")),
                (6, 28, tr("Tau-Tag")),
                (7, 17, tr("Welt-Emoji-Tag")),
                (7, 22, tr("Pi-Annäherungstag")),
                (8, 8, tr("Weltkatzentag")),
                (9, 19, tr("Sprich-wie-ein-Pirat-Tag")),
                (9, 22, tr("Hobbit-Tag")),
                (10, 21, tr("Zurück-in-die-Zukunft-Tag")),
                (10, 23, tr("Tag des Mols")),
                (10, 31, tr("Entwicklerweihnachten (OCT 31 = DEC 25)")),
                (11, 19, tr("Welttoilettentag")),
                (11, 23, tr("Fibonacci-Tag")),
                (11, 30, tr("Computer Security Day")),
        ):
            self._add_holiday(name, date(self._year, month, day))

        self._add_holiday_1st_thu_of_may(tr("Welt-Passwort-Tag"))
        self._add_holiday_last_fri_of_jul(tr("Sysadmin-Day"))
        self._add_holiday_2nd_tue_of_oct(tr("Ada-Lovelace-Tag"))

        # 256. Tag des Jahres: 13. September, in Schaltjahren 12. September
        self._add_holiday(tr("Tag des Programmierers"), date(self._year, 1, 1) + timedelta(days=255))

        for month in range(1, 13):
            day = date(self._year, month, 13)
            if day.isoweekday() == 5:
                self._add_holiday(tr("Freitag, der 13."), day)

    def _populate_subdiv_by_augsburg_holidays(self):
        if self._year >= 1650:
            self._add_holiday_aug_8(tr("Augsburger Friedensfest"))


def generate_calendar(
        start_year: int,
        end_year: int,
        region: str,
        output_file: str,
        categories: list,
        title: str = "Deutsche Feiertage",
        metadata_file: Optional[str] = None
) -> None:
    state = region

    calendar = Calendar()
    calendar.add('prodid', 'icalendar-python')
    calendar.add('version', '2.0')
    calendar.add('calscale', 'GREGORIAN')
    calendar.add('X-WR-CALNAME', title)
    calendar.add('X-APPLE-LANGUAGE', 'de')
    calendar.add('X-APPLE-REGION', 'DE')

    holidays_by_date = {}

    for year in range(start_year, end_year + 1):
        state_holidays = GermanyWithAugsburg(
            years=year,
            subdiv=None if state == "DE" else state.split("_", 1)[0],
            categories=categories,
            language="de",
        )
        for day in sorted(state_holidays.keys()):
            names = state_holidays.get_list(day)
            for name in names:
                month_day = (day.month, day.day, name)
                if month_day not in holidays_by_date:
                    holidays_by_date[month_day] = []
                holidays_by_date[month_day].append(day)

    # The file name keeps UIDs distinct when several calendars are subscribed at once.
    calendar_id = Path(output_file).stem
    dtstamp = datetime.now(timezone.utc)

    def add_event(name: str, start: date, uid_key: str, yearly_count: Optional[int] = None) -> None:
        uid = str(uuid.uuid5(UID_NAMESPACE, f"{calendar_id}/{name}/{uid_key}"))
        event = Event()
        event.add('dtstamp', dtstamp)
        event.add('uid', uid)
        event.add('dtstart', start)
        event.add('class', 'PUBLIC')
        event.add('summary', name)
        event['SUMMARY'].params['LANGUAGE'] = 'de'
        event.add('transp', 'TRANSPARENT')
        event.add('categories', 'Feiertag')
        event.add('X-APPLE-UNIVERSAL-ID', uid)
        if yearly_count:
            event.add('rrule', {'freq': 'YEARLY', 'count': yearly_count})
        calendar.add_component(event)

    year_count = end_year - start_year + 1
    for (_, _, name), dates in holidays_by_date.items():
        if len(dates) == year_count:  # All years have this holiday
            # The start year moves with every release, so it must not be part of the UID.
            add_event(name, dates[0], "yearly", year_count)
        else:  # Individual events for movable holidays or missing years
            for day in dates:
                add_event(name, day, day.isoformat())

    with open(output_file, "wb") as f:
        f.write(calendar.to_ical())

    if metadata_file:
        metadata = {
            "title": title,
            "region": region,
            "start_year": start_year,
            "end_year": end_year,
            "categories": [str(cat) for cat in categories],
            "generated_at": dtstamp.isoformat(),
            "holidays": sorted(set(name for (_, _, name) in holidays_by_date.keys()))
        }
        with open(metadata_file, "w", encoding="utf-8") as meta_out:
            json.dump(metadata, meta_out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate German public holidays as iCal file.")
    parser.add_argument("--from-year", type=int, help="Start year")
    parser.add_argument("--to-year", type=int, help="End year")
    parser.add_argument("--years-range", nargs=2, type=int, metavar=('BEFORE', 'AFTER'),
                        help="Relative range in years from current year, e.g., -3 5")
    parser.add_argument("--region", type=str, default="DE", help="Region or subdivision (e.g. DE, BY)")
    parser.add_argument("--output", type=str, default="feiertage.ics", help="Output file name")
    parser.add_argument("--with-unofficial", action="store_true", help="With unofficial holidays")
    parser.add_argument("--with-public", action="store_true", help="With public holidays")
    parser.add_argument("--with-catholic", action="store_true", help="With catholic holidays")
    args = parser.parse_args()

    today_year = date.today().year

    if args.years_range:
        before, after = args.years_range
        start_year = today_year + before
        end_year = today_year + after
    else:
        start_year = args.from_year or today_year
        end_year = args.to_year or today_year

    categories = []
    if args.with_unofficial:
        categories.append(UNOFFICIAL)
    if args.with_public:
        categories.append(PUBLIC)
    if args.with_catholic:
        categories.append(CATHOLIC)

    generate_calendar(start_year, end_year, args.region, args.output, categories)

#!/usr/bin/env python3
import sys, os
import argparse
import urllib.request
import urllib.error
import json


def build_arguments_parser(description):
    parser = argparse.ArgumentParser(description)

    parser.add_argument('-n', '--token',
                        dest="token",
                        required=True,
                        help="Zenduty webhook URL (or integration key) assigned to this service")
    parser.add_argument('-e', '--notification-type',
                        dest="notification_type",
                        required=True,
                        help="icinga2 notification source (host/service)",
                        choices=["service", "host"])
    parser.add_argument('-t', "--escalation-level",
                        dest="escalation_level",
                        required=True,
                        help='icinga2 notification-type ("PROBLEM", "RECOVERY", "FLAPPINGSTART", etc ...)')
    parser.add_argument('-f', '--additional-fields',
                        action="append",
                        dest="field",
                        help="additional fields/details to send")
    return parser


def get_fields(field_array):
    if field_array is None:
        return {}
    to_ret=dict(f.split("=", 1) for f in field_array)
    return to_ret


def main():
    try:
        description = "collect arguments for zenduty"
        parser = build_arguments_parser(description)
        args = parser.parse_args()
        # "pager" holds the full Webhook URL from Integrations > Configure; it
        # already carries the region host (US: events.zenduty.com,
        # EU: events.imr.eu.xurrent.com) and the account identifier.
        # A bare integration key still works and goes to the US region.
        if args.token.startswith("https://"):
            # the gateway 307-redirects a slash-less URL and urllib will not re-POST
            url = args.token.rstrip("/") + "/"
            token = url.rstrip("/").rsplit("/", 1)[-1]
        else:
            url = "https://events.zenduty.com/api/integration/icinga2/{}/".format(args.token)
            token = args.token
        data_to_send = {
            "token": token,
            "notification_type": args.notification_type,
            "escalation_level": args.escalation_level,
            "fields": get_fields(args.field)
        }
        data = json.dumps(data_to_send).encode("utf-8")
        req = urllib.request.Request(url, data, {'Content-Type': 'application/json'})
        f = urllib.request.urlopen(req, timeout=10)
        response = f.read()
        f.close()
        sys.exit(0)
    except urllib.error.HTTPError as e:
        print("{} {}".format(e, e.read().decode("utf-8", "replace")))
        sys.exit(4)
    except Exception as e:
        print(str(e))
        sys.exit(4)


main()

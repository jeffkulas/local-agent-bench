# Moving service settings to JSON

Each legacy/services/<name>.ini becomes config/<name>.json. Leave legacy/ as it is.

1. A service's settings are the [service] section of its file; a setting missing there comes from the [service]
   section of legacy/defaults.ini.
2. Keys are lower case. These are renamed: listen_port -> port, timeout -> timeout_s, max_retries -> retries,
   debug_mode -> debug, upstreams -> hosts. Other keys keep their (lower case) names.
3. timeout_s is a whole number of seconds. Old values may be written 30 (seconds), 30s, 2m, 1h or 1500ms; ms
   values round up to the next whole second.
4. port and retries are numbers.
5. Any value yes/no, true/false or on/off (in any case) becomes true or false. 1 and 0 are not booleans.
6. hosts is a list: the old value is a comma-separated list; spaces around items are dropped, and so are empty
   items. A setting whose list ends up empty is left out.
7. The keys listed in the [deprecated] section of legacy/defaults.ini (keys = a, b) are dropped wherever they
   appear. config/DROPPED.txt lists each one dropped, as a line "<service>: <key>", one line per service and key,
   sorted.
8. Secrets: the value of a key ending in _password, _token or _secret is never written. It becomes
   "${SERVICE_KEY}": the service name and the key, joined by _, in capitals, with any - in the service name
   written as _ (db_password in the service api becomes "${API_DB_PASSWORD}").
9. A section [env.<envname>] in a service file holds that environment's settings. They go under
   "environments": {"<envname>": {...}} with the same rules. A setting whose value (after the rules) is the same
   as the service's own value is left out; an environment with nothing left is left out; "environments" is left
   out when it is empty.
10. All other values stay text, with spaces at both ends trimmed. "name" is the service file's name without
    .ini. In the JSON, "name" comes first and the other keys follow in sorted order.
11. JSON files use 2-space indents and end with a newline.

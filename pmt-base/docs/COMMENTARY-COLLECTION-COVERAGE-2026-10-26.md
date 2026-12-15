# Commentary collection coverage — 2026-10-26

## What the archive actually contains

The 42,984 transcript rows come from two separate paths: 39,123 rows in the live commentary
archive and 3,861 rows from the older `broadcast_alpha.py` pipeline. The live archive is not a
multi-league radio collection. It is mostly a small set of TV/IPTV feeds, plus three isolated
audio sources.

| Captured source | Rows | Unidentified game rows | Collection note |
|---|---:|---:|---|
| IPTV Tennis Channel 2 | 21,708 | 16,406 | Largest source; one tennis channel, captured on a broad schedule |
| IPTV FS1 | 6,886 | 14 | Several sports carried by one channel |
| IPTV ESPN | 4,001 | 23 | Archived, but not in the current gate configuration |
| IPTV ESPNU | 2,914 | 0 | NCAAF and some basketball |
| IPTV NBA TV | 1,671 | 10 | Archived, but not in the current gate configuration |
| IPTV NBC | 853 | 0 | Historical NFL and NCAAF captures |
| WBNS 97.1 team radio | 456 | 0 | Ohio State–Iowa; manually piped into the ingester |
| NFL RedZone | 452 | 0 | Logged-in playback on Micah's home box, piped to the server |
| KFAN team radio | 182 | 0 | Vikings radio; manually piped into the ingester |

Tennis Channel 2 produced **75.6% unidentified rows within that source**. It also produced
**99.7% of all unidentified rows** in the archive. All other live sources together produced
17,233 rows, of which 47 were unidentified. This points first to source scope and source-specific
content: the TC2 capture can include studio segments, previews, replay coverage, or a different
match from the one used to decide that tennis is live. The strict two-player name matcher and ASR
misspellings can add failures, but the unknown-row count is not a count of missed live games.

The current TC2 configuration uses a daily 02:00–16:00 UTC window and starts when the scoreboard
reports any tennis match live. That is sport-level gating; it does not establish that the stream is
carrying that specific match. See [`commentary_channels.json`](../commentary_channels.json) and
[`commentary_gate.py`](../commentary_gate.py).

## Existing capture paths

- `commentary_gate.py` manages the configured IPTV URLs. The configuration currently contains
  FS1, ESPNU, Tennis Channel 2, NBC, and an inert RedZone entry with no server URL. ESPN and NBA TV
  have archived rows but are not in this configuration now.
- `commentary_ingest.py` can transcribe audio supplied on stdin. Team radio has been captured by
  manually piping streams into it; there is no team-radio scheduler or router in this repository.
- A logged-in player can run on the home desktop and its audio can be piped over SSH to the server.
  RedZone is a demonstrated example of that path. Authenticated playback has not been established
  as a server-side provider integration.
- `broadcast_alpha.py` is a separate stream-to-transcript path used for the World Cup and esports
  recordings. It does not turn the team-radio map into a live capture service.

At inspection on October 26, the minute cron for `commentary_gate.py` was present. No
`commentary_ingest.py` or `broadcast_alpha.py` capture process was running at 21:12 UTC.

## Radio station map versus capture coverage

LegendaryPicks has a team-to-station map at `data/radio-stations.json`, last marked updated
2026-08-06. Its `verified` flag and station URL are directory metadata; they do not establish that a
match was captured and transcribed on this server.

| League | Teams with a station entry | Entries marked `verified` |
|---|---:|---:|
| NFL | 32 | 31 |
| MLB | 30 | 6 |
| NBA | 30 | 8 |
| NHL | 32 | 9 |
| MLS | 30 | 1 |

The map is a valuable routing inventory, but many values point to iHeart or TuneIn player pages
rather than a raw media URL. A server-side collector needs a playable audio URL or an authorized
logged-in playback session, and each source still needs a game-level check that it carries the
match being recorded.

Two read-only media probes were made from this server:

- The mapped Inter Miami MLS AAC HLS URL returned audio streams to `ffprobe`. This confirms that
  at least one direct station stream is reachable and decodable here; it does not confirm live
  match commentary at the time of the probe.
- The mapped KFAN iHeart player-page URL returned HTTP 403 when passed directly to `ffprobe`.
  That says the page URL is not itself a usable FFmpeg input here; it does not rule out the station
  through a supported player session or on the logged-in desktop.

`ffmpeg` is installed on the server; `streamlink` is not. The proven desktop-to-server pipe means
the collection system does not need every platform login stored on the server. A desktop capture
can supply audio to the existing ingester. For a direct raw stream, the server can supply it
directly. Provider logins, DRM, geoblocks, and game-audio availability must be checked per source.

## Recommended order of work

1. Keep source coverage separate from transcript game resolution. For each candidate source, log
   its team or channel, URL type (`raw_audio`, `player_page`, or `desktop_session`), access result,
   game being carried, capture timestamps, and whether transcript rows were emitted.
2. Prove one game end to end from a direct team-radio URL and one from logged-in desktop playback.
   Record whether each stream is actually carrying the target game, not just whether the URL opens.
3. Use those results to route active games to sources from the radio map. Start with available and
   measured streams; don't treat every mapped station as capture-ready.
4. Recompute unidentified rates per source after coverage is broadened. Then sample transcripts
   from the confirmed live-game feeds for semantic extraction evaluation.

The immediate evidence supports a collection-source investigation before changing the tennis
matcher. Matcher instrumentation can still be useful, but it will not tell us whether the channel
was airing the target game unless capture records include source and game-level evidence.

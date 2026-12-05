#!/usr/bin/env bash
# ElevenLabs audio for reel-winter (the proxy injects the API key: no auth header; one request at a time; mp3_44100_128;
# on HTTP 429 wait 20 s and retry). Credit budget: <= 2 takes per line, no music generation (the Orlando bed is reused).
# Usage: tools/gen-audio.sh vo <line 1-5> <take> [fast]  -> assets/audio/vo/<hook|detail|wax|winter|cta>_t<take>.mp3 (+ .json alignment, .cost)
#          line 1 = hook, 2 = pre-winter Detail, 3 = protection, 4 = winter routine, 5 = payoff/CTA
#          "fast" = the faster-reading variant of a line (only used if a take overran its window)
#        tools/gen-audio.sh stt <path-without-ext> [ext]  -> <path>.words.json (Scribe word timings)
set -uo pipefail
cd "$(dirname "$0")/.."
A=assets/audio; API=https://api.elevenlabs.io/v1; VID=TX3LPaxmHKxFdv7VOQHJ   # Liam
LINES=(
  "[casual] Winter roads leave salt and grit all over your car."
  "[casual] Before the first storm, we deep-clean the rims, scrub the mats, and hand-wash the paint."
  "[casual] Then we finish with ceramic-infused spray wax to help protect the paint."
  "[casual] Once the roads get salty, a monthly QuickWash clears away the buildup and refreshes that wax."
  "[casual] Book your winter Detail in the QuickWash app. We'll meet you in your driveway."
)
FAST=(
  "[quickly] Winter roads leave salt and grit all over your car."
  "[quickly] Before the first storm, we deep-clean the rims, scrub the mats, and hand-wash the paint."
  "[quickly] Then we finish with ceramic-infused spray wax to help protect the paint."
  "[quickly] Once the roads get salty, a monthly QuickWash clears away the buildup and refreshes that wax."
  "[quickly] Book your winter Detail in the QuickWash app. We'll meet you in your driveway."
)
post() { # out-file url body  -> echoes the HTTP code; retries on 429
  local code
  for try in 1 2 3 4 5; do
    code=$(curl -sS -D "$1.hdr" -o "$1" -w '%{http_code}' -X POST "$2" -H 'Content-Type: application/json' --data "$3")
    [ "$code" = 429 ] && { echo "429, waiting 20 s" >&2; sleep 20; continue; }
    break
  done
  echo "$code"
}
case "$1" in
  vo)
    N=(x hook detail wax winter cta); f=$A/vo/${N[$2]}_t$3; [ -s "$f.mp3" ] && { echo "exists $f"; exit 0; }
    if [ "${4:-}" = fast ]; then txt="${FAST[$(($2-1))]}"; else txt="${LINES[$(($2-1))]}"; fi
    body=$(python3 -I -c 'import json,sys; print(json.dumps({"text": sys.argv[1], "model_id": "eleven_v3", "voice_settings": {"stability": 0.5}}))' "$txt")
    code=$(post "$f.resp" "$API/text-to-speech/$VID/with-timestamps?output_format=mp3_44100_128" "$body")
    if [ "$code" != 200 ]; then echo "ERR $code $f: $(head -c 300 "$f.resp")"; rm -f "$f.resp" "$f.resp.hdr"; exit 1; fi
    python3 -I -c 'import json,base64,sys; d=json.load(open(sys.argv[1])); open(sys.argv[2]+".mp3","wb").write(base64.b64decode(d["audio_base64"])); json.dump(d["alignment"], open(sys.argv[2]+".json","w"))' "$f.resp" "$f"
    { echo "text: $txt"; grep -i -E '^(character-cost|x-character-count|request-id)' "$f.resp.hdr" | tr -d '\r'; } > "$f.cost"; rm -f "$f.resp" "$f.resp.hdr"; echo "ok $f.mp3 $(tr '\n' ' ' < "$f.cost")" ;;
  stt)
    t=$2; [ -s "$t.words.json" ] && { echo "exists $t"; exit 0; }
    for try in 1 2 3 4 5; do
      code=$(curl -sS -o "$t.words.json" -w '%{http_code}' -X POST $API/speech-to-text -F model_id=scribe_v1 -F timestamps_granularity=word -F "file=@$t.${3:-mp3}")
      [ "$code" = 429 ] && { sleep 20; continue; }; break
    done
    [ "$code" = 200 ] && echo "ok $t" || { echo "ERR $code $t: $(head -c 200 "$t.words.json")"; rm -f "$t.words.json"; } ;;
esac

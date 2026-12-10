#!/bin/bash
# GitHub'in Mac sunucusunda widget'i dener: adimlar.txt'deki adimlari sirayla yapar, ekran goruntusu alir.
#   bekle N | tikla SAGDAN_X USTTEN_Y (tasarim px) | yaz METIN | enter | foto AD
cd "$(dirname "$0")"
mkdir -p ../../ekran
while read -r komut a b; do
  case "$komut" in
    bekle) sleep "$a" ;;
    tikla) cliclick "c:$(swift konum.swift "$a" "$b")" ;;
    yaz) cliclick w:300 "t:$a${b:+ $b}" ;;
    enter) cliclick kp:return ;;
    foto) screencapture -x "../../ekran/$a.png" ;;
  esac
done < adimlar.txt
pgrep -x "$1" >/dev/null && echo "Uygulama hala calisiyor" || { echo "UYGULAMA KAPANMIS"; exit 1; }

#!/usr/bin/env python3
"""
bin_to_xml_reversible.py

Crea un file XML che contiene:
 - <version><major>..</major><minor>..</minor><patch>..</patch></version>
 - <bin encoding="base64">...</bin>
 - <length>...</length>  (lunghezza originale in bytes)
 - <crc>....</crc>      (opzionale — può essere costante o calcolata)

Fornisce anche la funzione per estrarre il binario originale dall'XML.
"""
from typing import Optional
import base64
import binascii
import xml.etree.ElementTree as ET
import argparse
import sys
import os
import struct
from src.crc import crc16_with_preset

# === UTIL ===
def indent_xml(elem: ET.Element, level: int = 0) -> None:
    """Applica indentazione per rendere leggibile l'XML."""
    i = "\n" + level * "  "
    if len(elem):
        if not elem.text or not elem.text.strip():
            elem.text = i + "  "
        for child in elem:
            indent_xml(child, level + 1)
        if not elem.tail or not elem.tail.strip():
            elem.tail = i
    else:
        if level and (not elem.tail or not elem.tail.strip()):
            elem.tail = i

# === Funzione di packing (crea XML) ===
def create_firmware_xml(
    bin_file_path: str,
    xml_file_path: str
) -> None:
    """
    Legge il file binario, lo incapsula in XML e salva su xml_file_path.
    """
    with open(bin_file_path, "rb") as f:
        bin_data = f.read()

    # codifica base64 (una sola linea)
    bin_base64 = base64.b64encode(bin_data).decode("ascii")

    # radice
    root = ET.Element("firmware")

    # versione
    version_elem = ET.SubElement(root, "version")
    version_major = bin_data[4]
    version_minor = bin_data[5]
    version_patch = struct.unpack_from("<H", bin_data, 6)[0]
    ET.SubElement(version_elem, "major").text = f"{version_major:02d}"
    ET.SubElement(version_elem, "minor").text = f"{version_minor:02d}"
    ET.SubElement(version_elem, "patch").text = f"{version_patch:02d}"

    # lunghezza (in bytes) per verifica dopo estrazione
    ET.SubElement(root, "length").text = str(len(bin_data))

    # bin (con attributo encoding)
    bin_elem = ET.SubElement(root, "bin", {"encoding": "base64"})
    bin_elem.text = bin_base64

    # CRC
    crc_to_write = crc16_with_preset(bin_data, "CRC-16-XMODEM")
    ET.SubElement(root, "crc").text = f"{crc_to_write:04X}"

    # salva XML con indentazione
    indent_xml(root)
    tree = ET.ElementTree(root)
    tree.write(xml_file_path, encoding="utf-8", xml_declaration=True)
    print(f"✅ XML creato: {xml_file_path} (len={len(bin_data)} bytes)")

# === Funzione di unpacking (estrae il bin originale dall'XML) ===
def extract_firmware_bin(
    xml_file_path: str,
    out_bin_file_path = None):

    """
    Estrae il binario dall'XML e lo salva su out_bin_file_path.
    """
    tree = ET.parse(xml_file_path)
    root = tree.getroot()

    # trova elementi
    bin_elem = root.find("bin")
    if bin_elem is None or not bin_elem.text:
        raise ValueError("Nessun tag <bin> trovato o vuoto nell'XML")

    encoding = bin_elem.attrib.get("encoding", "base64").lower()
    if encoding != "base64":
        raise ValueError(f"Encoding '{encoding}' non supportato. Questo script supporta solo base64.")

    # decodifica base64
    try:
        bin_data = base64.b64decode(bin_elem.text)
    except Exception as e:
        raise ValueError(f"Errore durante decodifica base64: {e}")

    # verifica lunghezza
    length_elem = root.find("length")
    if length_elem is None or not length_elem.text:
        raise ValueError("Tag <length> mancante o vuoto nell'XML; impossibile verificare la lunghezza.")
    expected_len = int(length_elem.text)
    actual_len = len(bin_data)
    if expected_len != actual_len:
        raise ValueError(f"Mismatch lunghezza: expected {expected_len} bytes, got {actual_len} bytes")
    else:
        print(f"✔ lunghezza verificata: {actual_len} bytes")

    # verifica CRC
    crc_elem = root.find("crc")
    if crc_elem is None or not crc_elem.text:
        raise ValueError("Tag <crc> mancante nell'XML; impossibile verificare CRC.")
    xml_crc = int(crc_elem.text.strip(), 16)

    computed_crc = crc16_with_preset(bin_data, "CRC-16-XMODEM")
 
    if xml_crc != computed_crc:
        raise ValueError(f"CRC mismatch: xml {xml_crc:04X} != computed {computed_crc:04X}")
    else:
        print(f"✔ CRC verificato: {computed_crc:04X}")

    if out_bin_file_path == None:
        return bin_data
    else:
        # scrive file binario estratto
        with open(out_bin_file_path, "wb") as out_f:
            out_f.write(bin_data)
        print(f"✅ Bin estratto e salvato: {out_bin_file_path}")

# === CLI minimale ===
def main(argv):
    parser = argparse.ArgumentParser(description="Pack/unpack firmware binary into/from XML (reversible).")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_pack = sub.add_parser("pack", help="Crea XML a partire da file binario")
    p_pack.add_argument("bin_in", help="path del file binario sorgente")
    p_pack.add_argument("xml_out", help="path del file XML di destinazione")

    p_unpack = sub.add_parser("unpack", help="Estrai bin dal file XML")
    p_unpack.add_argument("xml_in", help="path del file XML")
    p_unpack.add_argument("bin_out", help="path del file binario di uscita")

    args = parser.parse_args(argv)

    if args.cmd == "pack":
        if not os.path.isfile(args.bin_in):
            print(f"File non trovato: {args.bin_in}", file=sys.stderr)
            sys.exit(1)
        create_firmware_xml(
            args.bin_in,
            args.xml_out,
        )

    elif args.cmd == "unpack":
        if not os.path.isfile(args.xml_in):
            print(f"File non trovato: {args.xml_in}", file=sys.stderr)
            sys.exit(1)
        extract_firmware_bin(
            args.xml_in,
            args.bin_out,
        )

if __name__ == "__main__":
    main(sys.argv[1:])

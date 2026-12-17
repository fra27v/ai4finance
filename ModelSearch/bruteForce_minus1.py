#!/usr/bin/env python3
"""
bruteForce_minus1.py
Create a generation made of "minus one indicator" children from a single parent net ID.

Usage:
    python3 bruteForce_minus1.py <NetID> [--min-indicators N] [--outgen NEXTGEN]

Defaults:
 - Will write to <nextGenerationNumber><populationFileSuffix> in the same format as bruteForce.py
 - Will not produce a child that results in zero indicators (configurable via --min-indicators)
"""

import sys
import os
import argparse
import config

import nnEncoding
import evolution

def removeIndicator(aIndicators, removeIndex):
    """Return (changed, newIndicators) where changed is True if removeIndex was present."""
    if removeIndex in aIndicators:
        newIndicators = [i for i in aIndicators if i != removeIndex]
        return True, newIndicators
    else:
        return False, aIndicators.copy()

def genFromId(netId):
    """Extract generation number from an ID string like '35G30' -> 35 (fallback if helper not present)."""
    try:
        return int(netId.split('G')[0])
    except Exception:
        # fallback try: read via nnEncoding if available
        try:
            return nnEncoding.genFromId(netId)
        except Exception:
            raise ValueError(f"Cannot infer generation from netId '{netId}'")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("netid", help="Parent network ID (e.g. 35G30)")
    parser.add_argument("--min-indicators", type=int, default=1,
                        help="Minimum number of indicators allowed for a child (default: 1)")
    args = parser.parse_args()

    netId = args.netid
    try:
        netDetails = nnEncoding.getNetDetailsFromArchive(netId)
    except Exception as e:
        print(f"ERROR: cannot read details for {netId}: {e}")
        sys.exit(2)

    # Basic info from archive
    print("Parent details:", netDetails)
    parent_gen = genFromId(netId)
    nextGenerationNumber=nnEncoding.get_current_generation()+1

    features = netDetails['Indicators']   # dna string
    shape = netDetails.get('Model', '')
    attention = netDetails.get('Attention', '')

    # decode parent's indicator list
    indicators_list = nnEncoding.load_indicators()
    decoded = nnEncoding.decodeDna(features)
    print(f"Parent {netId} indicators decoded -> {decoded} (count={len(decoded)})")

    if len(decoded) <= args.min_indicators:
        print(f"Parent has {len(decoded)} indicators which is <= min-indicators ({args.min_indicators}). Nothing to remove.")
        sys.exit(0)

    # prepare output population file
    nextPopulationFile = f"{nextGenerationNumber}{config.fileNames['populationFileSuffix']}"
    print(f"Writing minus-1 children to: {nextPopulationFile}")

    header = "ID,Indicators,Model,Attention"
    with open(nextPopulationFile, "w") as nextPopulation:
        nextPopulation.write(header + "\n")
        nextPopulationCounter = 0

        # iterate *possible* indicator indices (0..nbIndicators-1)
        nbIndicators = len(indicators_list)
        for i in range(nbIndicators):
            changed, newIndicators = removeIndicator(decoded, i)
            if not changed:
                # indicator not present in parent, skip
                # print(f"skip {i}: not in parent")
                continue
            if len(newIndicators) < args.min_indicators:
                print(f"skip removing {i}: would produce {len(newIndicators)} indicators (< min)")
                continue

            # build encoding & string using your evolution helper
            try:
                nextIndicatorsCode, _tmp = evolution.buildPopulationString(
                    nextGenerationNumber,
                    nextPopulationCounter,
                    newIndicators,
                    shape,
                    indicators_list,
                    attention
                )
            except Exception as e:
                # fallback attempt if buildPopulationString signature differs
                try:
                    nextIndicatorsCode = evolution.buildPopulationString(
                        nextGenerationNumber,
                        nextPopulationCounter,
                        newIndicators,
                        shape,
                        indicators_list,
                        attention
                    )
                except Exception as e2:
                    print(f"ERROR building child for remove index {i}: {e} / {e2}")
                    continue

            nextNNString = f"{nextGenerationNumber}{config.fileNames['generationDirectorySuffix']}{nextPopulationCounter},{nextIndicatorsCode},{shape},{attention}"
            nextPopulation.write(nextNNString + "\n")
            print(f"child #{nextPopulationCounter}: removed indicator {i} -> {newIndicators}")
            nextPopulationCounter += 1

    print("Done. Created", nextPopulationCounter, "children.")
    print("You can now run your normal pipeline on the generated population file.")

if __name__ == "__main__":
    main()

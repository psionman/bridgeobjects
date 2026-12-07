# Version  history for bridgeobjects

## Version 0.1.39 - 7 December 2026
1. Fix trick winner calculation in pbn parsing

## Version 0.1.38 - 6 December 2026
1. Move tests to root directory

## Version 0.1.37 - 6 December 2026
1. Remove extraneous print statements
2. Fix bug in call to play in parse pbn
3. Fix trick winner calculation in pbn parsing

## Version 0.1.36 - 5 December 2026
1. Add Role enum
2. Allow card names like 'DQ' (denomination + rank)
3. Refactor contract _analyse_auction
4. Fix Contract modifier handling
5. Refactor pbn parsing and creation
6. Tests all working

## Version 0.1.35 - 25 August 2026
1. Add card images

## Version 0.1.34 - 15 August 2026
1. Display __str__

## Version 0.1.33 - 15 August 2026
1. Display __str__

## 0.1.32 - 24 July 2025
1. Reorganise for uv

## 0.1.32 - 21 July 2025
1. Remove icecream
2. Initialise hand shape

## 0.1.29 - 07 Mar 2024
1. Rationalise modifier in contract

## 0.1.28 - 01 Feb 2024
1. Refactor hand
2. File load pbn to handle BBO files

## 0.1.27 - 7 Jan 2024
1. Fix calls in Auction

## 0.1.26 - 13 Oct 2023
1. Add icecream

## 0.1.25 - 18 Sep 2023
1. Add auction to pbn string

## 0.1.24 - 21 Jul 2023
1. Fix tricks in parse_pbn and add sealer to pbn string on board

## 0.1.23 - 01 Jul 2023
1. Fix  pbn X and XX

## 0.1.22 - 29 Jun 2023
1. refactor and linting

## 0.1.21 - 11 May 2023
1. Remove Result from pbn str

## 0.1.20 - 05 May 2023
1. Create seven_six

## 0.1.19 - 05 Mar 2023
1. Fix vulnerability in scoring

## 0.1.18 - 19 Jan 2023
1. Add VULNERABILITY to constants

## 0.1.17 - 31 Dec 2022
1.contract.py
    * fix scoring bug ans refactor
    * add json functionality
2. trick.py
    * add json functionality
    * auction.py
    * add json functionality
3. _parse_pbn_string.py
    * support for seat_calls (not implemented)

## 0.1.16 - 24 Nov 2022
1. change output format of create_pbn_board
2. fix trick winner in _parse pbn_string
3. allow "" in contract name

## 0.1.15 - 23 Oct 2022
1. Repair tab option in file_operations

## 0.1.13 - 29 Sept 2022
1. Make player dealer(not declarer in pbn auction

## 0.1.14 - 29 Sept 2022
1. Repair tab option in file_operations

## 0.1.13 - 29 Sept 2022
1. Make player dealer(not declarer in pbn auction

## 0.1.12 - 5 Feb 2022
1. Various changes around cardplay esp. scoring and results

## 0.1.11 - 15 Nov 2021
1. contract.py : add scoring
2. constants.py : scoring constants

## 0.1.10 - 8 Nov 2021
1. board.py : add declarers_tricks
2. file_operations.py: Results type check

## 0.1.9 - 8 Nov 2021
1. board.py not updated

## 0.1.8 - 8 Nov 2021
1. auction.play: add seat_calls
2. board.py: add declarers_tricks and optimum_result_table
3. constants.py: add DENOMINATION_NAMES, remove CARD_RANKS and consolidate into CARD_VALUES
4. contract.py: add level and target_tricks
5. file_operations: add Result and OptimumResultTable in pbn

## 0.1.7 - 25 Oct 2021
1. Add CARD_RANKS to Constants

## 0.1.6 - 15 Oct 2021
1. Add CARD_VALUES to Constants
2. Correct bug when a board is created without event

## 0.1.5 - 7 Oct 2021
1. list to List in hand.py sort_card_list

## 0.1.4 - 2 Oct 2021
1. Check suit exists in list before removal in hands.py._get_shortest_suit

## 0.1.3 - 29 Sept 2021
1. Changes to contract, file_operations, hand and trick for cardplay

## 0.1.2 - 23 Aug 2021
1. Test Contract modifier and tidy up high_card_left in sort_card

## 0.1.1 - 23 Aug 2021
1. Expose Denomination

## 0.1.0 - 23 Aug 2021
1. Implement typing

## 0.0.20 - 04 Aug 2021
1. Improve event and board in file_operations

## 0.0.19 - 17 July 2021
1. Update 'super'

## 0.0.18 - 03 July 2021
1. Add leader property to Contract and improve _auction_analysis

## 0.0.17 - 02 July 2021
1. Add auction keyword to Contract

## 0.0.16 - 30 June 2021
1. Add level to contract and improve _auction_analysis

## 0.0.15 - 03 June 2021
1. Expose version in bridgeobjects.VERSION

## 0.0.14 - 03 June 2021
1. Update Trick and Card for cardplay

## 0.0.13 - 21 May 2021
1. Add is_honour setter to Card and improve Card eq, ne etc.

## 0.0.12 - 13 May 2021
1. Various changes to Board, Hand, Constants, and Trick for card play

## 0.0.11 - 05 May 2021
1. Various changes to Board, Hand, Constants, and Trick for card play

## 0.0.10 - 17 January 2021
1. Use Denomination in Hand suit_points

## 0.0.9 - 16 January 2021
1. Make repeated null events take UUID value

## 0.0.8 - 18 November 2020
1. Initialise event in parse_pbn and improve regex in test

## 0.0.7 - 18 November 2020
1. Problem in parse_pbn

## 0.0.6 - 18 November 2020
1. Changed return type of Board.build_fourth_hand

## 0.0.5 - 29 October 2020
1. Added is_honour to Card
2. Hand cards by suit can take string or Suit parameter

## 0.0.4 - 24 October 2020
1. Bugs in file objects

## 0.0.3 - 16 October 2020
1. Expose parse_lin

## 0.0.2 - 16 October 2020
1. Expose parse_lin

## 0.0.1 -
1. Expose parse_pbn

## 0.0.0 -
1. Created and uploaded


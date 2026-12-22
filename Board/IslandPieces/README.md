# Island board pieces: uploaded asset ids (Gumdrop, 2026-12-22)

Made by `../build_island_pieces.py` (in `../IslandPieces.blend`); one FBX + look file per piece, uploaded as a Roblox Model each.
Each stands on a closed disc (solid underside). To change one: rebuild, export it, upload as a new version of the same id
(`PATCH /assets/v1/assets/<id>`), re-import into both places' ArtCatalog.

| Model | Asset id |
|---|---|
| Piece_AppleTower | 111706549854352 |
| Piece_Astronaut | 126456471634735 |
| Piece_BeachBall | 79090518411048 |
| Piece_BeanConductor | 102776974864034 |
| Piece_CakeDigger | 117602386183756 |
| Piece_CandyApple | 110847107306342 |
| Piece_Cone | 110014631813949 |
| Piece_CupcakeKnight | 110178887244386 |
| Piece_DonutStack | 85999466880106 |
| Piece_FarmerMallow | 109187490771315 |
| Piece_Geyser | 131108190843448 |
| Piece_GhostGumdrop | 73267789674866 |
| Piece_GingerSoldier | 117955677231101 |
| Piece_GlazeBot | 98709486014057 |
| Piece_JellyEngine | 79104569794471 |
| Piece_MallowStack | 90248158432864 |
| Piece_NuggetMiner | 133452642507967 |
| Piece_PartyCake | 120240837519048 |
| Piece_PilotTaffy | 81087294483606 |
| Piece_PuddingCup | 99941231447930 |
| Piece_Pumpkin | 133515060454842 |
| Piece_Sandcastle | 132737783999414 |
| Piece_SodaBottle | 85133205415328 |
| Piece_SugarKing | 103767157372216 |
| Piece_TaffyJet | 105495311820533 |
| Piece_Truffle | 124078804114921 |
| Piece_Gumball | 70411039677939 |
| Piece_CandyClown | 133615262345220 |

2026-12-22: faces ray-cast onto the surface (`surface_face`), arms and feet on 17 pieces (`limbs`), Astronaut visor face;
all re-uploaded as new versions. Piece_Gumball (Smiley Gumball, the default piece): parts colored FF3C78 get the
attribute `SeatTint` at import and take the seat color.
2026-12-22 (later): no hands or feet on any piece, smile tubes turned outward (the mouth flickered); all re-uploaded.
Piece_CandyClown (the Candy Clown, given for joining the Qlown Studio community) added.

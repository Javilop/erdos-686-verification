import Questions
import BlockATG.Erdos686

/- ZeHua Lu supplied the mathematical proofs and the Lean development
   at DOI 10.5281/zenodo.25519038. These are statement adapters. -/
set_option autoImplicit false
namespace Review686

theorem old_main_no : ¬ oldMain := BlockATG.not_erdos_686
theorem old_square_no : ¬ oldSquare := BlockATG.not_erdos_686_square
theorem main_no : ¬ newMain := BlockATG.not_erdos_686
theorem square_no : ¬ newSquare := BlockATG.not_erdos_686_square

end Review686

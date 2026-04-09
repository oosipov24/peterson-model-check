from model_check import check_algorithm


def main() -> None:
    peterson = check_algorithm("peterson")
    assert peterson["safety_holds"], "Peterson should satisfy mutual exclusion"
    assert len(peterson["deadlocks"]) == 0, "Peterson should be deadlock-free in this model"

    naive = check_algorithm("naive_flags")
    assert naive["safety_holds"], "The naïve flag protocol still preserves mutual exclusion"
    assert len(naive["deadlocks"]) > 0, "The naïve flag protocol should deadlock"

    racey = check_algorithm("racey_no_wait")
    assert not racey["safety_holds"], "The racey protocol should violate mutual exclusion"

    print("All expected verification outcomes were confirmed.")


if __name__ == "__main__":
    main()

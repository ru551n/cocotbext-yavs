import cocotb


@cocotb.test()
async def extended_identifiers_are_case_sensitive(dut):
    assert dut["\\Cnt\\"].value == 0
    assert dut["\\cnt\\"].value == 1

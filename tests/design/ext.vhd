library ieee;
use ieee.std_logic_1164.all;

-- extended identifiers differ only in case: both are distinct objects
entity ext is
  port (clk : in std_logic; q : out std_logic);
end entity;

architecture rtl of ext is
  signal \Cnt\ : std_logic := '0';
  signal \cnt\ : std_logic := '1';
begin
  q <= \Cnt\;
end architecture;

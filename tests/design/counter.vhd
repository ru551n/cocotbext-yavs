library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity counter is
  generic (WIDTH : natural := 4);
  port (clk, rst : in std_logic; count : out unsigned(WIDTH - 1 downto 0));
end entity;

architecture rtl of counter is
  signal c : unsigned(WIDTH - 1 downto 0) := (others => '0');
begin
  process (clk) begin
    if rising_edge(clk) then
      if rst = '1' then c <= (others => '0'); else c <= c + 1; end if;
    end if;
  end process;
  count <= c;
end architecture;

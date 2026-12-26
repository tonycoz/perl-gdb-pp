#!perl
use v5.36;
use Test::More;
use lib "t/lib";
use GdbTesting qw(run_gdb);

my $out = run_gdb(<<'CODE',
our @av = qw(1 2 3);
our %hv = ( a => 1, b => 2 );
study
CODE
                  [
                   "b Perl_pp_study",
                   "r",
                   "p &PL_sv_undef",
                   "call get_av(\"av\", 0)",
                   "call get_hv(\"hv\", 0)",
                   "p &PL_sv_zero",
                   "p &PL_sv_yes",
                   "q"
                  ]);
 SKIP:
{
    skip "Failed to run", 1
        unless $out;
    like($out, qr/\$1 = NULL\(undef\)/, "simple undef");
    like($out, qr/\$2 = PVAV/, "array");
    like($out, qr/\$3 = PVHV/, "hash");
    like($out, qr/\$4 = \w+\(IV: 0, NV: 0\.0/, "sv_zero");
    like($out, qr/\$5 = \w+\(IV: 1, NV: 1\.0/, "sv_yes");
}

done_testing;

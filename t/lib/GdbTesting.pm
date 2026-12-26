package GdbTesting;
use v5.36;
use File::Temp;
use Exporter "import";
our @EXPORT_OK = qw(run_gdb);
use IPC::Run qw(run);

my $perl = $ENV{GDBPERL} or die "No GDBPERL defined\n";

sub run_gdb($perl_code, $gdb_cmds) {
    my $fh = File::Temp->new;
    print $fh "$_\n" for @$gdb_cmds;
    close $fh or die $!;
    my @run = ( "gdb", "--batch",
                "-x", "./perl-gdbinit",
                "-x", $fh->filename,
                "--args", $perl, "-e", $perl_code );
    my $out;
    run \@run, '<&-', '>pty>', \$out, '>pty>', \$out;
    
    if ($out =~ /Python Exception (.*)/) {
        ::diag("Failed to compile: $1");
        print STDERR $out;
        return;
    }
    utf8::decode($out);
    return $out;
}

1;

package GdbTesting;
use v5.36;
use File::Temp;
use Exporter "import";
our @EXPORT_OK = qw(run_gdb);

my $perl = $ENV{GDBPERL} or die "No GDBPERL defined\n";

sub run_gdb($perl_code, $gdb_cmds) {
    my $fh = File::Temp->new;
    print $fh "$_\n" for @$gdb_cmds;
    close $fh or die $!;
    my @run = ( "gdb", "-x", "./perl-gdbinit", "-x", $fh->filename,
        "--args", $perl, "-e", $perl_code );
    #print STDERR "<$_>\n" for @run;
    open my $gdb, "-|", @run
        or die "Cannot open gdb pipe: $!";
    my $out = '';
    while (<$gdb>) {
        $out .= $_;
    }
    
    if ($out =~ /Python Exception (.*)/) {
        ::diag("Failed to compile: $1");
        print STDERR $out;
        return;
    }
    return $out;
}

1;

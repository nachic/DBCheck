"""
Main CLI application for SQLite data quality checker.
"""

import click
from pathlib import Path

from db_generator import create_database
from quality_checker import check_database_quality
from normalization_analyzer import analyze_database_normalization
from report_generator import generate_report


@click.group()
def cli():
    """SQLite Data Quality Checker - Analyze database quality and normalization."""
    pass


@cli.command()
@click.option('--output', '-o', default='test_database.db', help='Output database file path')
def generate_db(output):
    """Generate a synthetic SQLite database for testing."""
    click.echo(f"Generating synthetic database at {output}...")
    try:
        create_database(output)
        click.echo(click.style("✓ Database generated successfully!", fg='green'))
    except Exception as e:
        click.echo(click.style(f"✗ Error generating database: {e}", fg='red'))
        raise click.Abort()


@cli.command()
@click.option('--db', '-d', required=True, help='Path to SQLite database file')
@click.option('--config', '-c', default=None, help='Path to YAML configuration file (optional)')
@click.option('--output', '-o', default='quality_report.html', help='Output HTML report file path')
def check(db, config, output):
    """Check data quality and normalization of a SQLite database."""
    # Validate database file exists
    if not Path(db).exists():
        click.echo(click.style(f"✗ Database file not found: {db}", fg='red'))
        raise click.Abort()
    
    # Validate config file if provided
    if config and not Path(config).exists():
        click.echo(click.style(f"✗ Config file not found: {config}", fg='red'))
        raise click.Abort()
    
    click.echo("Analyzing database quality...")
    
    try:
        # Run quality checks
        quality_results = check_database_quality(db, config)
        click.echo(click.style("✓ Quality analysis completed", fg='green'))
        
        # Run normalization analysis
        click.echo("Analyzing normalization...")
        norm_results = analyze_database_normalization(db)
        click.echo(click.style("✓ Normalization analysis completed", fg='green'))
        
        # Generate report
        click.echo("Generating HTML report...")
        generate_report(quality_results, norm_results, output)
        click.echo(click.style(f"✓ Report generated at {output}", fg='green'))
        
        # Print summary
        click.echo("\n" + "="*50)
        click.echo("SUMMARY")
        click.echo("="*50)
        click.echo(f"Overall Quality Score: {quality_results['quality_score'] * 100:.2f}%")
        click.echo(f"Normalization Score: {norm_results['overall_score']:.2f}%")
        click.echo(f"Tables Analyzed: {quality_results['checked_tables']}")
        click.echo("="*50)
        
    except Exception as e:
        click.echo(click.style(f"✗ Error during analysis: {e}", fg='red'))
        import traceback
        traceback.print_exc()
        raise click.Abort()


if __name__ == '__main__':
    cli()

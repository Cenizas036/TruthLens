"""TruthLens CLI."""
import click

@click.group()
def cli():
    """TruthLens — Fake News Detection System"""
    pass

@cli.command()
@click.argument("url")
def check(url):
    """Check an article URL for credibility."""
    from .analysis.text_analyzer import TextAnalyzer, ClaimExtractor, SourceCredibilityScorer
    scorer = SourceCredibilityScorer()
    source = scorer.score_domain(url)
    click.echo(f"\n🔍 TruthLens Analysis")
    click.echo(f"{'='*50}")
    click.echo(f"URL: {url}")
    click.echo(f"Domain credibility: {source['score']:.0%} ({source['category']})")

@cli.command()
@click.option("--text", required=True)
def analyze(text):
    """Analyze text for misinformation indicators."""
    from .analysis.text_analyzer import TextAnalyzer, ClaimExtractor
    analyzer = TextAnalyzer()
    result = analyzer.analyze(text)
    extractor = ClaimExtractor()
    claims = extractor.extract(text)
    credibility = result["linguistic_credibility"]
    icon = "✅" if credibility > 0.7 else "⚠️" if credibility > 0.4 else "🚨"
    click.echo(f"\n{icon} Linguistic Credibility: {credibility:.0%}")
    click.echo(f"  Sensationalism: {result['sensationalism_score']:.0%}")
    click.echo(f"  Emotional manipulation: {result['emotional_manipulation']['total_score']:.0%}")
    click.echo(f"  Source citations: {result['source_citation_count']}")
    if claims:
        click.echo(f"\n📋 Extracted {len(claims)} verifiable claims:")
        for c in claims[:5]:
            click.echo(f"  • {c['claim'][:80]}...")

if __name__ == "__main__":
    cli()

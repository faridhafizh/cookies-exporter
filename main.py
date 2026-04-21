import click
import os
from core.unified_api import get_cookies_from_all_browsers, filter_cookies
from core.exporter import export_json, export_csv, export_netscape
from core.browser_detector import get_all_browsers

@click.command()
@click.option('--browser', '-b', type=str, help='Specific browser to export from (e.g., Chrome, Brave, Edge, Firefox). Default is all.')
@click.option('--domain', '-d', type=str, help='Filter cookies by domain (contains string).')
@click.option('--format', '-f', type=click.Choice(['json', 'csv', 'netscape']), default='json', help='Export format. Default is json.')
@click.option('--output', '-o', type=str, help='Output file path.')
@click.option('--detect-only', is_flag=True, help='Only detect browsers and print as JSON.')
@click.option('--json', 'json_output', is_flag=True, help='Output extracted cookies as JSON to stdout instead of file.')
def main(browser, domain, format, output, detect_only, json_output):
    """
    Cookie Exporter - Export browser cookies easily.
    """
    detected = get_all_browsers()
    
    if detect_only:
        import json as json_lib
        print(json_lib.dumps(detected))
        return

    if not detected:
        if not json_output:
            click.echo("No supported browsers detected.")
        return

    selected_browsers = []
    if browser:
        selected_browsers = [b for b in detected if browser.lower() in b["name"].lower()]
        if not selected_browsers:
            if not json_output:
                click.echo(f"No browser found matching '{browser}'.")
            return
    else:
        selected_browsers = detected

    all_cookies = get_cookies_from_all_browsers()
    
    if browser:
        all_cookies = [c for c in all_cookies if any(sb["name"].lower() in c.browser.lower() for sb in selected_browsers)]

    if domain:
        all_cookies = filter_cookies(all_cookies, domain=domain)

    if not all_cookies:
        if not json_output:
            click.echo("No cookies found matching the criteria.")
        return

    if json_output:
        import json as json_lib
        print(json_lib.dumps([c.to_dict() for c in all_cookies]))
        return

    click.echo(f"Found {len(all_cookies)} cookies.")

    # Determine default output filename if not provided
    if not output:
        output = f"cookies.{format}"

    if format == 'json':
        export_json(all_cookies, output)
    elif format == 'csv':
        export_csv(all_cookies, output)
    elif format == 'netscape':
        export_netscape(all_cookies, output)

    click.echo(f"Successfully exported {len(all_cookies)} cookies to {output}")

if __name__ == "__main__":
    main()

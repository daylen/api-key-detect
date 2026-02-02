import os, re, itertools

ignored = ['.git', 'node_modules', 'bower_components', '.sass-cache', '.png', '.ico', '.mov']
api_key_min_entropy_ratio = 0.5
api_key_min_length = 7

def pairwise(iterable):
    a, b = itertools.tee(iterable)
    next(b, None)
    return zip(a, b)

def token_is_api_key(token):
    if len(token) < api_key_min_length:
        return (False, '')
    entropy = 0
    for a, b in pairwise(list(token)):
        if not ((a.islower() and b.islower()) or (a.isupper() and b.isupper()) or (a.isdigit() and b.isdigit())):
            entropy += 1
    return (float(entropy) / len(token) > api_key_min_entropy_ratio, float(entropy) / len(token))

def line_contains_api_key(line):
    for token in re.findall(r"[\w]+", line):
        result = token_is_api_key(token)
        if result[0]:
            return (True, result[1])
    return (False, '')

def scan_file(path_to_file):
    with open(path_to_file, encoding='utf-8') as f:
        for number, line in enumerate(f, 1):
            result = line_contains_api_key(line)
            if result[0]:
                print('\033[1m' + path_to_file + ' : Line ' + str(number) + ' : Entropy ' + str(result[1]) + '\033[0m')
                print(line)

def scan_dir(path):
    for dirpath, _, filenames in os.walk(path):
        for name in filenames:
            if name[0] == '.':
                continue
            fullpath = os.path.join(dirpath, name)
            if any(ignore in fullpath for ignore in ignored):
                continue
            scan_file(fullpath)

if __name__ == "__main__":
    import sys
    if len(sys.argv) == 1:
        print('Please specify path.')
        sys.exit(0)
    path = sys.argv[1]
    print('Scanning directory: ' + path)
    print('Ignoring: ' + str(ignored))
    print('For tokens with minimum entropy ratio: ' + str(api_key_min_entropy_ratio))
    scan_dir(path)

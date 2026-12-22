def split_csv_line(line):
    '''Split one line of CSV into its fields (a list of strings).

    Fields are separated by commas. A field in double quotes may contain
    commas, and a doubled quote inside it stands for one quote character.
    'a,"b,c",d' -> ['a', 'b,c', 'd']
    '"say ""hi""",x' -> ['say "hi"', 'x']
    'a,,b' -> ['a', '', 'b']
    '''
    raise NotImplementedError

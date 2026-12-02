class StringDemo {
    public static void main(String[] args) {
        String word = "CHAI";
        char[] letters = {'C', 'H', 'A', 'I'};
        System.out.println(word.charAt(0));
        System.out.println(word.charAt(2));
        System.out.println(word.length());
        System.out.println(letters.length);
        System.out.println(word.charAt(word.length() - 1));
        System.out.println("\uD83D\uDE00".length());
    }
}

class ArrayDemo {
    public static void main(String[] args) {
        int[] scores = {12, 18, 25, 31};
        System.out.println(scores[0]);
        System.out.println(scores[1]);
        System.out.println(scores[2]);
        System.out.println(scores.length);
        System.out.println(scores[scores.length - 1]);
        System.out.println(new int[0].length);
        for (int index : new int[]{-1, 4}) {
            try {
                System.out.println(scores[index]);
            } catch (ArrayIndexOutOfBoundsException error) {
                System.out.println(error.getClass().getSimpleName());
            }
        }
    }
}
